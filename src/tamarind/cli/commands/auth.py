"""`tamarind auth` — credential management."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

import httpx
import typer

from ... import browser_login, rest
from ..._v1.switch import FileFlagCache
from ...config import config_dir, save_profile
from ...errors import AuthError, BrowserSignInRequired, UsageError
from ...http import HTTPClient
from ...oauth import ClientCredentials, TokenSource, client_credentials_token_url, token_url_for
from .. import output
from ..v1.generic import ContractGroup

app = typer.Typer(no_args_is_help=True, cls=ContractGroup)

_CLIENT_FIELDS = ("client_id", "client_secret")


def _check_key(
    api_base: str, api_key: str | None, credentials: TokenSource | None = None
) -> bool:
    """Return True if the key (or the client credentials' token) authenticates against
    the job API (v1's, when v1 is on for it)."""
    with HTTPClient(
        api_base, api_key, flag_cache=FileFlagCache(config_dir()), credentials=credentials
    ) as client:
        try:
            rest.get_jobs(client, limit=1)
            return True
        except BrowserSignInRequired:
            # Not a rejected key: the organization wants the browser sign-in. Callers decide.
            raise
        except AuthError:
            return False


def _is_terminal() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty()


def _may_ask(state) -> bool:
    """Questions are only asked of a person at a terminal, never in JSON mode."""
    return not state.output.json and _is_terminal()


_METHODS = {
    "1": "key", "key": "key", "api": "key", "api key": "key", "apikey": "key",
    "2": "browser", "browser": "browser", "web": "browser",
}  # fmt: skip


def _ask_method() -> str:
    """"How do you want to sign in?" Enter picks the API key; anything unclear asks again."""
    typer.echo("How do you want to sign in?")
    typer.echo("  1) API key (default)")
    typer.echo("  2) Browser: your normal Tamarind sign-in (only where your admin has turned CLI sign-in on)")
    while True:
        answer = typer.prompt("Choose 1 or 2", default="1", show_default=False).strip().lower()
        if answer in _METHODS:
            return _METHODS[answer]
        typer.echo("Please type 1 or 2.")


@app.command()
def login(
    ctx: typer.Context,
    api_key: str | None = typer.Option(
        None, "--api-key", help="API key. If omitted, you'll be prompted.", show_default=False
    ),
    client_id: str | None = typer.Option(
        None,
        "--client-id",
        help=(
            "Store a service account's client ID and secret instead of an API key. "
            "You'll be prompted for the secret."
        ),
        show_default=False,
    ),
    no_verify: bool = typer.Option(False, "--no-verify", help="Skip verifying the key."),
    web: bool = typer.Option(
        False,
        "--web",
        help=(
            "Sign in through your browser instead of with a key: you get a "
            "link and a code, approve them in the browser, and the CLI keeps a sign-in that "
            "renews itself until your organization's sign-in period ends. Works only where "
            "your admin has turned CLI sign-in on."
        ),
    ),
    no_browser: bool = typer.Option(
        False,
        "--no-browser",
        help="When signing in through the browser: show the link and code, never open a browser.",
    ),
) -> None:
    """Store an API key, or a service account's client ID and secret, in the current
    profile (~/.tamarind/config.json), or sign in through the browser.

    At a terminal, plain `tamarind auth login` asks which: API key (press Enter) or the
    browser. `--web` goes straight to the browser; `--api-key` and `--client-id` go
    straight to a key or client credentials. Scripts, pipes and --json never get the
    question: plain `auth login` asks for the key, as before.

    Get a key from https://app.tamarind.bio (Settings → API), or set
    TAMARIND_API_KEY in the environment to skip storing one. A service account that
    signs in with OAuth has a client ID and secret instead: pass --client-id and enter
    the secret when asked, or set TAMARIND_CLIENT_ID and TAMARIND_CLIENT_SECRET. The
    secret is never taken from the command line, where other users and logs can see it.
    """
    state = ctx.obj
    cfg = state.config()
    if web:
        if api_key is not None or client_id is not None:
            raise UsageError("--web signs in through the browser: don't pass --api-key or --client-id with it.")
        if state.explicit_credentials():
            raise UsageError("--web signs in through the browser: don't pass --api-key or --client-id before `auth`.")
        _login_web(state, cfg, no_browser=no_browser)
        return
    if no_browser and client_id is not None:
        raise UsageError("--no-browser is for the browser sign-in: don't pass --client-id with it.")
    if api_key is None and client_id is None and not state.explicit_credentials() and _may_ask(state):
        if _ask_method() == "browser":
            _login_web(state, cfg, no_browser=no_browser)
            return
    if client_id is not None:
        if api_key is not None:
            raise UsageError("Pass --api-key or --client-id, not both.")
        if not client_id.strip():
            raise UsageError("--client-id is empty.")
        _login_client(state, cfg, client_id.strip(), verify=not no_verify)
        return
    key = api_key or typer.prompt("Tamarind API key", hide_input=True)
    key = key.strip()

    if not no_verify:
        try:
            accepted = _check_key(cfg.api_base, key)
        except BrowserSignInRequired as refused:
            _offer_browser(state, cfg, refused, no_browser=no_browser)
            return
        if not accepted:
            raise AuthError("That API key was rejected by the API. Not saved.")

    save_profile(cfg.profile, api_key=key, forget=_CLIENT_FIELDS)
    # One profile, one way to sign in: a browser sign-in it held is ended and forgotten.
    _note_replaced_login(state, browser_login.forget_login(config_dir(), cfg.profile, timeout=3.0))
    output.emit(
        {"ok": True, "profile": cfg.profile, "verified": not no_verify},
        state.output,
        human=f"Saved API key to profile '{cfg.profile}'.",
    )


def _offer_browser(state, cfg, refused: BrowserSignInRequired, *, no_browser: bool) -> None:
    """The organization refuses keys here. At a terminal: say so and offer the browser
    sign-in. Otherwise the error stands (exit 3). Nothing is saved either way."""
    if not _may_ask(state):
        raise refused
    typer.echo(refused.message, err=True)
    if not typer.confirm("Sign in through the browser now?", default=True):
        raise refused
    _login_web(state, cfg, no_browser=no_browser)


def _note_replaced_login(state, told: bool | None) -> None:
    if told is False:
        output.info("The browser sign-in this replaces could not be ended at its server; it ends by itself.", state.output)


def _login_web(state, cfg, *, no_browser: bool) -> None:
    """Sign in through the browser. The link and the code go to stderr (one JSON line in
    JSON mode), so stdout stays one document."""
    mode = state.output

    def announce(code) -> None:
        if mode.json:
            typer.echo(json.dumps(browser_login.describe_json(code)), err=True)
            return
        opening = not no_browser and browser_login.can_open_browser()
        typer.echo(browser_login.describe(code, opening=opening), err=True)
        if opening:
            browser_login.open_browser(code)

    signed = browser_login.sign_in(
        cfg.api_base,
        cfg.profile,
        config_dir(),
        announce=announce,
        client_name=browser_login.computer_name(),
    )
    # One profile, one way to sign in: the key or client credentials it held are gone.
    # The address it was made at is kept with the profile, so later commands go there.
    browser_login.keep_or_end(
        config_dir(),
        cfg.profile,
        lambda: save_profile(
            cfg.profile,
            api_base=cfg.api_base,
            catalog_base=browser_login.custom_catalog_base(cfg.catalog_base, cfg.profile),
            forget=("api_key", *_CLIENT_FIELDS),
        ),
    )
    until = _until(signed.refresh_expires_at)
    if signed.earlier_ended is False:
        output.info("The earlier sign-in could not be ended at its server; it ends by itself.", mode)
    output.emit(
        {
            "ok": True,
            "profile": cfg.profile,
            "method": "browser",
            "signInEndsAt": signed.refresh_expires_at,
        },
        mode,
        human=(
            f"Signed in. Profile '{cfg.profile}' stays signed in until {until}."
            if until
            else f"Signed in. Profile '{cfg.profile}'."
        ),
    )


def _until(value: str | None) -> str | None:
    """An ISO time as ``2026-12-01 10:00 UTC``."""
    if not value:
        return None
    try:
        when = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return when.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _login_client(state, cfg, client_id: str, *, verify: bool) -> None:
    # On stderr, so --json output stays one document.
    secret = typer.prompt("Client secret", hide_input=True, err=True).strip()
    if not secret:
        raise UsageError("The client secret is empty.")
    if verify:
        # Its own token source, not the process's shared one: a secret that fails here
        # leaves nothing behind.
        credentials = ClientCredentials(client_id, secret, token_url=client_credentials_token_url(cfg.api_base))
        try:
            # The token first, so a refusal there keeps its reason (not enabled, bad secret).
            credentials.token()
        except AuthError as exc:
            raise AuthError(f"{exc.message} Not saved.", detail=exc.detail) from None
        if not _check_key(cfg.api_base, None, credentials):
            raise AuthError("Those client credentials were rejected by the API. Not saved.")
    save_profile(cfg.profile, client_id=client_id, client_secret=secret, forget=("api_key",))
    _note_replaced_login(state, browser_login.forget_login(config_dir(), cfg.profile, timeout=3.0))
    output.emit(
        {"ok": True, "profile": cfg.profile, "clientId": client_id, "verified": verify},
        state.output,
        human=f"Saved client ID {client_id} and its secret to profile '{cfg.profile}'.",
    )


def _browser_status(state, cfg) -> None:
    store = browser_login.LoginStore(config_dir())
    stored = store.read(cfg.profile) or {}
    ended = bool(stored.get("ended"))
    same_address = stored.get("token_url") == token_url_for(cfg.api_base)
    verified = False
    if not ended and same_address:
        verified = _check_key(cfg.api_base, None, cfg.client_credentials())
        # A renewal the server refuses along the way ends the sign-in.
        stored = store.read(cfg.profile) or {}
        ended = bool(stored.get("ended"))
    ends_at = stored.get("refresh_expires_at")
    if ended:
        line = "ended. Run `tamarind auth login --web` again."
    elif not same_address:
        where = httpx.URL(str(stored.get("token_url") or "")).host or "another address"
        line = f"browser sign-in made at {where}, not at this API address"
    else:
        until = _until(ends_at)
        line = (
            f"browser sign-in{f', until {until}' if until else ''} "
            f"({'verified' if verified else 'not verified'})"
        )
    output.emit(
        {
            "profile": cfg.profile,
            "hasKey": False,
            "hasClientCredentials": False,
            "signedInThroughBrowser": True,
            "signInEnded": ended,
            "signInEndsAt": ends_at,
            "verified": verified,
        },
        state.output,
        human=f"profile:      {cfg.profile}\nsign-in:      {line}",
    )


@app.command()
def status(ctx: typer.Context) -> None:
    """Show the active profile and whether its credentials work."""
    state = ctx.obj
    cfg = state.config()
    if cfg.uses_browser_login:
        _browser_status(state, cfg)
        return
    credentials = cfg.client_credentials()
    if credentials is not None:
        verified = _check_key(cfg.api_base, None, credentials)
        output.emit(
            {
                "profile": cfg.profile,
                "hasKey": False,
                "hasClientCredentials": True,
                "clientId": cfg.client_id,
                "verified": verified,
            },
            state.output,
            human=(
                f"profile:      {cfg.profile}\n"
                f"client id:    {cfg.client_id} "
                f"({'verified' if verified else 'not verified'})"
            ),
        )
        return
    verified = cfg.has_key and _check_key(cfg.api_base, cfg.api_key)
    result = {
        "profile": cfg.profile,
        "hasKey": cfg.has_key,
        "verified": verified,
    }
    human = (
        f"profile:      {cfg.profile}\n"
        f"api key:      {'configured' if cfg.has_key else 'not configured'} "
        f"({'verified' if verified else 'not verified'})"
    )
    output.emit(result, state.output, human=human)


@app.command()
def logout(ctx: typer.Context) -> None:
    """Sign out: remove the stored API key, client ID and secret, or browser sign-in from
    the current profile. A browser sign-in is also ended at the server; if the server can't
    be reached it is still forgotten here, and you are told the server wasn't."""
    state = ctx.obj
    cfg = state.config()
    entry = browser_login.LoginStore(config_dir()).read(cfg.profile)
    had_client = _profile_has_client(cfg.profile)
    told = browser_login.forget_login(config_dir(), cfg.profile, timeout=10.0)
    save_profile(cfg.profile, api_key="", make_current=False, forget=_CLIENT_FIELDS)
    if entry is not None:
        human = f"Signed out of profile '{cfg.profile}'."
        if told is False:
            until = _until(entry.get("refresh_expires_at"))
            human = (
                f"Signed out of profile '{cfg.profile}' on this computer. The server could not be "
                "reached, so it was not told"
                + (f"; the sign-in ends by itself on {until}." if until else ".")
            )
        output.emit({"ok": True, "profile": cfg.profile, "serverNotified": told}, state.output, human=human)
        return
    output.emit(
        {"ok": True, "profile": cfg.profile},
        state.output,
        human=(
            f"Cleared API key and client credentials for profile '{cfg.profile}'."
            if had_client
            else f"Cleared API key for profile '{cfg.profile}'."
        ),
    )


def _profile_has_client(profile: str) -> bool:
    from ...config import _read_store

    stored = _read_store().get("profiles", {}).get(profile, {})
    return any(stored.get(name) for name in _CLIENT_FIELDS)
