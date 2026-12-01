"""Signing in through the browser: the sign-in, the stored token and its renewal, the end of
a sign-in, and that no code or token is ever shown. A fake server stands in for the website."""

from __future__ import annotations

import json
import logging
import os
import stat
import threading
import time
from urllib.parse import parse_qsl

import httpx
import pytest
import respx
from typer.testing import CliRunner

import tamarind
from tamarind import Tamarind, browser_login, config, oauth
from tamarind._v1.client import Tamarind as V1Client
from tamarind.cli.commands import auth as auth_cmd
from tamarind.cli.main import app
from tamarind.errors import AuthError, BrowserSignInRequired, ExitCode, TamarindError
from tamarind.http import HTTPClient

API = "https://app.tamarind.bio/api/"
START_URL = API + "oauth/device_authorization"
TOKEN_URL = API + "oauth/token"
REVOKE_URL = API + "oauth/revoke"
STAGING_API = "https://staging.tamarind.bio/api/"
DEVICE_CODE = "dc_device_code_value"
USER_CODE = "WXYZ-1234"
REFRESH = "rt_long_lived_value"
ENDS = "2026-12-01T10:00:00.000Z"
ENDED_TEXT = "Your Tamarind sign-in has ended. Run `tamarind auth login --web` again."
SECRETS = (DEVICE_CODE, USER_CODE, REFRESH)
runner = CliRunner()


def approved(token: str = "at_1", *, refresh: str = REFRESH, ends: str = ENDS) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": 3600,
            "refresh_token": refresh,
            "refresh_expires_at": ends,
        },
    )


def refused(error: str, text: str, status: int = 400, **headers: str) -> httpx.Response:
    return httpx.Response(status, json={"error": error, "error_description": text}, headers=headers)


START_BODY = {
    "device_code": DEVICE_CODE,
    "user_code": USER_CODE,
    "verification_uri": "https://clerk.example.test/device",
    "verification_uri_complete": f"https://clerk.example.test/device?user_code={USER_CODE}",
    "expires_in": 600,
    "interval": 5,
}


def form(request: httpx.Request) -> dict[str, str]:
    return dict(parse_qsl(request.content.decode()))


def _answer(answer):
    if isinstance(answer, Exception):
        raise answer
    return answer


class Server:
    """The three sign-in addresses and the jobs list, with what each was asked."""

    def __init__(self, router: respx.MockRouter, api: str = API):
        self.router = router
        self.starts: list[dict[str, str]] = []
        self.polls: list[dict[str, str]] = []
        self.refreshes: list[dict[str, str]] = []
        self.client_grants: list[dict[str, str]] = []
        self.revokes: list[dict[str, str]] = []
        self.job_tokens: list[str] = []
        self.minted = 1
        self.start_answer: httpx.Response | Exception = httpx.Response(200, json=START_BODY)
        self.poll_answers: list[httpx.Response | Exception] = [approved()]
        self.refresh_answer = None  # a function of the request, or the default grant
        self.revoke_answer: httpx.Response | Exception = httpx.Response(200, json={})
        self.jobs_answers: list[httpx.Response] = []
        self.jobs_forever: httpx.Response | None = None
        router.post(api + "oauth/device_authorization").mock(side_effect=self._start)
        router.post(api + "oauth/token").mock(side_effect=self._token)
        # A service account's grant goes to the API host's token endpoint, not the website's.
        router.post(oauth.client_credentials_token_url(api)).mock(side_effect=self._client_grant)
        router.post(api + "oauth/revoke").mock(side_effect=self._revoke)
        router.get(api + "jobs").mock(side_effect=self._jobs)

    def _start(self, request):
        self.starts.append(form(request))
        return _answer(self.start_answer)

    def _token(self, request):
        body = form(request)
        if body["grant_type"] == browser_login.DEVICE_GRANT:
            self.polls.append(body)
            return _answer(self.poll_answers.pop(0) if len(self.poll_answers) > 1 else self.poll_answers[0])
        assert body["grant_type"] != "client_credentials", "client credentials went to the website's token endpoint"
        self.refreshes.append(body)
        if self.refresh_answer is not None:
            return self.refresh_answer(request)
        self.minted += 1
        return approved(f"at_{self.minted}", refresh=body["refresh_token"])

    def _client_grant(self, request):
        body = form(request)
        assert body["grant_type"] == "client_credentials", "a sign-in grant went to the API host"
        self.client_grants.append(body)
        return httpx.Response(200, json={"access_token": "tok_client", "token_type": "Bearer", "expires_in": 3600})

    def _revoke(self, request):
        self.revokes.append(form(request))
        return _answer(self.revoke_answer)

    def _jobs(self, request):
        self.job_tokens.append(request.headers["x-api-key"])
        if self.jobs_forever is not None:
            return self.jobs_forever
        if self.jobs_answers:
            return self.jobs_answers.pop(0)
        return httpx.Response(200, json={"jobs": []})


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("TAMARIND_API_BASE", API)
    for name in ("TAMARIND_API_KEY", "TAMARIND_PROFILE", "SSH_CONNECTION", "SSH_CLIENT", "SSH_TTY"):
        monkeypatch.delenv(name, raising=False)
    return tmp_path / "config"


@pytest.fixture
def sleeps(monkeypatch):
    """Polling never really waits; what it would have waited is recorded."""
    waited: list[float] = []
    monkeypatch.setattr(browser_login, "_sleep", waited.append)
    return waited


@pytest.fixture
def server(env, sleeps):
    with respx.mock(assert_all_called=False) as router:
        yield Server(router)


@pytest.fixture
def opened(monkeypatch):
    """Every browser the code tries to open."""
    urls: list[str] = []
    monkeypatch.setattr(browser_login.webbrowser, "open", lambda url, *a, **k: urls.append(url) or True)
    return urls


class Run:
    """A command's result. Errors the CLI turns into an exit code and a message arrive here as the
    exception the test runner caught: ``exit_code`` and ``error`` read it the way the CLI does."""

    def __init__(self, result):
        self.result = result
        exc = result.exception
        known = isinstance(exc, TamarindError)
        self.exit_code = exc.exit_code if known else result.exit_code
        self.error = exc.message if known else None
        self.stdout, self.stderr, self.output = result.stdout, result.stderr, result.output


def invoke(argv, input=None):
    return Run(runner.invoke(app, argv, input=input))


def login_web(*extra: str):
    return invoke(["--json", "auth", "login", "--web", *extra])


def stored(env, profile: str = "default") -> dict:
    return json.loads((env / "credentials.json").read_text())["logins"][profile]


def clock_at(env, seconds_from_expiry: float):
    """``time.time`` standing this many seconds from the stored token's end."""
    value = stored(env)["access_expires_at"] + seconds_from_expiry
    return lambda: value


def assert_no_secrets(*texts: object, extra: tuple[str, ...] = ()) -> None:
    for text in texts:
        for secret in (*SECRETS, *extra):
            assert secret not in str(text)


def sign_in_now(env, server, *, token: str = "at_1") -> None:
    """Sign in and leave the stored sign-in, as an earlier command would have."""
    server.poll_answers = [approved(token)]
    res = login_web()
    assert res.exit_code == 0, res.output


# -- the sign-in ----------------------------------------------------------------------------


def test_a_sign_in_waits_for_the_approval_and_stores_it(server, env, opened):
    server.poll_answers = [
        refused("authorization_pending", "The code has not been approved yet."),
        refused("authorization_pending", "The code has not been approved yet."),
        approved(),
    ]
    res = invoke(["--json", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0, res.output
    # One document on stdout, and nothing secret in it.
    assert json.loads(res.stdout) == {"ok": True, "profile": "default", "method": "browser", "signInEndsAt": ENDS}
    assert_no_secrets(res.stdout, extra=("at_1",))
    # The link and code went to stderr, as one JSON line.
    line = json.loads(res.stderr.strip().splitlines()[0])
    assert line == {
        "event": "device_code",
        "verificationUri": START_BODY["verification_uri"],
        "verificationUriComplete": START_BODY["verification_uri_complete"],
        "userCode": USER_CODE,
        "expiresIn": 600,
    }
    assert server.starts[0]["client_id"] == "tamarind-cli" and server.starts[0].get("client_name")
    assert len(server.polls) == 3
    assert all(p == {"grant_type": browser_login.DEVICE_GRANT, "device_code": DEVICE_CODE, "client_id": "tamarind-cli"} for p in server.polls)
    entry = stored(env)
    assert entry["refresh_token"] == REFRESH and entry["access_token"] == "at_1"
    assert entry["refresh_expires_at"] == ENDS and entry["token_url"] == TOKEN_URL
    assert opened == []


def test_each_wait_is_the_servers_interval_and_slow_down_adds_five(server, env, sleeps):
    server.start_answer = httpx.Response(200, json={**START_BODY, "interval": 3})
    server.poll_answers = [
        refused("authorization_pending", "x"),
        refused("slow_down", "Poll less often."),
        refused("authorization_pending", "x"),
        approved(),
    ]
    assert login_web("--no-browser").exit_code == 0
    assert sleeps == [3, 3, 8, 8]


def test_a_rate_limited_poll_waits_for_its_retry_after(server, env, sleeps):
    server.poll_answers = [
        refused("slow_down", "Too many requests. Try again later.", 429, **{"retry-after": "30"}),
        approved(),
    ]
    assert login_web("--no-browser").exit_code == 0
    assert sleeps == [5, 30]


def test_a_denied_sign_in_stops_with_the_servers_sentence(server, env):
    server.poll_answers = [refused("access_denied", "The sign-in was denied.")]
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.AUTH
    assert res.error == "The sign-in was denied."
    assert len(server.polls) == 1 and not (env / "credentials.json").exists()


def test_a_refusal_is_shown_as_the_server_wrote_it(server, env):
    text = "CLI sign-in is not turned on for your organization. Ask your admin or use an API key."
    server.poll_answers = [refused("access_denied", text, 403)]
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.AUTH
    assert res.error == text
    assert not (env / "credentials.json").exists()


def test_an_expired_code_stops_with_one_line(server, env):
    server.poll_answers = [refused("expired_token", "The code has expired. Start the sign-in again.")]
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.AUTH
    assert "expired before it was approved" in res.error and "tamarind auth login --web" in res.error
    assert len(server.polls) == 1


def test_the_codes_own_time_ends_the_wait(server, env, monkeypatch):
    now = [0.0]
    monkeypatch.setattr(browser_login, "_monotonic", lambda: now[0])
    monkeypatch.setattr(browser_login, "_sleep", lambda seconds: now.__setitem__(0, now[0] + seconds))
    server.start_answer = httpx.Response(200, json={**START_BODY, "expires_in": 12, "interval": 5})
    server.poll_answers = [refused("authorization_pending", "x")]
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.AUTH and "expired before it was approved" in res.error
    assert len(server.polls) == 3  # at 5 s, 10 s and 12 s: one last try at the end


def test_ctrl_c_stops_with_one_line_and_saves_nothing(server, env, monkeypatch):
    def interrupt(_seconds):
        raise KeyboardInterrupt

    monkeypatch.setattr(browser_login, "_sleep", interrupt)
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR and "Sign-in cancelled" in res.error
    assert not (env / "credentials.json").exists()


def test_a_start_that_answers_404_points_to_an_api_key(server, env):
    server.start_answer = httpx.Response(404, json={"error": "not_found"})
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.AUTH
    assert "isn't offered at app.tamarind.bio" in res.error and "API key" in res.error
    assert server.polls == []


def test_a_start_that_answers_503_says_to_try_again_shortly(server, env):
    server.start_answer = httpx.Response(503, json={"error": "temporarily_unavailable", "error_description": "Try again shortly."})
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR
    assert "unavailable right now. Try again shortly." in res.error
    assert server.polls == []


def test_a_poll_that_keeps_failing_gives_up(server, env):
    server.poll_answers = [httpx.Response(503, json={"error": "temporarily_unavailable"})]
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR and "unavailable right now" in res.error
    assert len(server.polls) == browser_login.MAX_POLL_FAILURES


def test_a_sign_in_answer_without_a_way_to_renew_is_refused(server, env):
    server.poll_answers = [httpx.Response(200, json={"access_token": "at_1", "expires_in": 3600})]
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR and "without a way to renew" in res.error
    assert not (env / "credentials.json").exists()


def test_the_human_screen_shows_the_link_the_code_and_one_line_of_care(server, env):
    res = invoke(["--no-json", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0, res.output
    assert START_BODY["verification_uri_complete"] in res.stderr
    assert USER_CODE in res.stderr
    assert "Approve only if you started this sign-in yourself." in res.stderr
    assert "Signed in. Profile 'default' stays signed in until 2026-12-01 10:00 UTC." in res.stdout
    assert_no_secrets(res.stdout, extra=("at_1",))


# -- the browser ----------------------------------------------------------------------------


def test_the_browser_opens_only_in_a_real_terminal_with_a_display(monkeypatch):
    class Tty:
        def isatty(self):
            return True

    monkeypatch.setattr(browser_login.sys, "stdout", Tty())
    monkeypatch.setattr(browser_login.sys, "stderr", Tty())
    monkeypatch.setattr(browser_login.sys, "platform", "darwin")
    assert browser_login.can_open_browser() is True
    monkeypatch.setenv("SSH_CONNECTION", "1.2.3.4 22 5.6.7.8 22")
    assert browser_login.can_open_browser() is False
    monkeypatch.delenv("SSH_CONNECTION")
    monkeypatch.setattr(browser_login.sys, "platform", "linux")
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    assert browser_login.can_open_browser() is False
    monkeypatch.setenv("DISPLAY", ":0")
    assert browser_login.can_open_browser() is True
    monkeypatch.setattr(browser_login.sys, "stdout", object())  # not a terminal: no isatty
    monkeypatch.setattr(browser_login.sys, "stdout", type("Pipe", (), {"isatty": lambda self: False})())
    assert browser_login.can_open_browser() is False


def test_no_browser_never_opens_one_and_a_terminal_opens_the_page_without_the_code(server, env, opened, monkeypatch):
    monkeypatch.setattr(browser_login, "can_open_browser", lambda: True)
    assert invoke(["--no-json", "auth", "login", "--web", "--no-browser"]).exit_code == 0
    assert opened == []
    res = invoke(["--no-json", "auth", "login", "--web"])
    assert res.exit_code == 0, res.output
    # The opener's command line is visible to others on the machine: no code in it.
    assert opened == [START_BODY["verification_uri"]]
    assert all(USER_CODE not in url and DEVICE_CODE not in url for url in opened)
    assert "Opening your browser" in res.stderr


def test_json_output_never_opens_a_browser(server, env, opened, monkeypatch):
    monkeypatch.setattr(browser_login, "can_open_browser", lambda: True)
    assert login_web().exit_code == 0
    assert opened == []


def test_web_with_a_key_or_a_client_id_is_a_usage_error(server, env):
    for args in (["--api-key", "sk_x"], ["--client-id", "svc_1"]):
        res = invoke(["--json", "auth", "login", "--web", *args])
        assert res.exit_code == ExitCode.USAGE, res.output
    res = invoke(["--json", "--api-key", "sk_x", "auth", "login", "--web"])
    assert res.exit_code == ExitCode.USAGE
    res = invoke(["--json", "--client-id", "svc_1", "auth", "login", "--web"])
    assert res.exit_code == ExitCode.USAGE
    assert invoke(["--json", "auth", "login", "--no-browser", "--client-id", "svc_1"]).exit_code == ExitCode.USAGE
    assert server.starts == []


def test_plain_login_still_asks_for_a_key(server, env):
    res = invoke(["--json", "auth", "login", "--no-verify"], input="sk_typed\n")
    assert res.exit_code == 0, res.output
    assert json.loads((env / "config.json").read_text())["profiles"]["default"] == {"api_key": "sk_typed"}
    assert server.starts == []


# -- what is stored -------------------------------------------------------------------------


@pytest.mark.skipif(os.name != "posix", reason="file modes are POSIX")
def test_the_stored_sign_in_is_private(server, env):
    sign_in_now(env, server)
    assert stat.S_IMODE((env / "credentials.json").stat().st_mode) == 0o600
    assert stat.S_IMODE((env / "credentials.lock").stat().st_mode) == 0o600
    assert stat.S_IMODE(env.stat().st_mode) == 0o700
    assert [p.name for p in env.iterdir() if p.name.startswith(".credentials")] == []  # no temporary file left


def test_a_sign_in_replaces_a_stored_key_and_client_credentials_and_the_reverse(server, env):
    config.save_profile("default", api_key="sk_profile", client_id="svc_1", client_secret="cs_1")
    sign_in_now(env, server)
    assert json.loads((env / "config.json").read_text())["profiles"]["default"] == {"api_base": API}
    assert config.load_config().uses_browser_login
    # A key replaces the sign-in, and the server is told the sign-in is over.
    res = invoke(["--json", "auth", "login", "--api-key", "sk_new", "--no-verify"])
    assert res.exit_code == 0, res.output
    assert server.revokes == [{"token": REFRESH, "token_type_hint": "refresh_token", "client_id": "tamarind-cli"}]
    assert json.loads((env / "credentials.json").read_text())["logins"] == {}
    assert not config.load_config().uses_browser_login and config.load_config().api_key == "sk_new"
    sign_in_now(env, server)
    cfg = config.load_config()
    assert cfg.uses_browser_login and cfg.api_key is None
    # Client credentials replace it too.
    config.save_profile("default", client_id="svc_1", client_secret="cs_1")
    res = invoke(["--json", "auth", "login", "--client-id", "svc_1", "--no-verify"], input="cs_1\n")
    assert res.exit_code == 0, res.output
    assert not config.load_config().uses_browser_login


def test_a_profile_has_its_own_sign_in(server, env):
    sign_in_now(env, server)
    server.poll_answers = [approved("at_other", refresh="rt_other")]
    res = invoke(["--json", "--profile", "work", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0, res.output
    assert stored(env, "default")["refresh_token"] == REFRESH and stored(env, "work")["refresh_token"] == "rt_other"


# -- using it -------------------------------------------------------------------------------


def jobs(*args: str):
    return invoke(["--json", "jobs", *args])


def test_commands_send_the_stored_token_and_the_next_command_reuses_it(server, env):
    sign_in_now(env, server)
    for _ in range(3):  # three commands, three processes' worth of state
        browser_login._SHARED.clear()
        assert jobs().exit_code == 0
    assert server.job_tokens == ["at_1"] * 3
    # No renewal at all: every renewal makes the server record another live token.
    assert server.refreshes == []


def test_the_token_is_renewed_a_minute_before_it_ends_and_the_renewal_is_kept(server, env, monkeypatch):
    sign_in_now(env, server)
    first = stored(env)["access_expires_at"]
    now = [first - 61]
    monkeypatch.setattr(time, "time", lambda: now[0])
    browser_login._SHARED.clear()
    assert jobs().exit_code == 0 and server.refreshes == []
    now[0] = first - 59
    browser_login._SHARED.clear()
    assert jobs().exit_code == 0
    assert server.refreshes == [{"grant_type": "refresh_token", "refresh_token": REFRESH, "client_id": "tamarind-cli"}]
    assert server.job_tokens == ["at_1", "at_2"]
    entry = stored(env)
    # The server returned the same long-lived value, and the new token is on file for the next command.
    assert entry["refresh_token"] == REFRESH and entry["access_token"] == "at_2"
    assert entry["access_expires_at"] == pytest.approx(now[0] + 3600)
    browser_login._SHARED.clear()
    assert jobs().exit_code == 0 and len(server.refreshes) == 1


def test_a_renewal_that_returns_a_new_long_lived_value_replaces_it(server, env, monkeypatch):
    sign_in_now(env, server)
    server.refresh_answer = lambda request: approved("at_9", refresh="rt_rotated", ends="2026-12-02T00:00:00.000Z")
    monkeypatch.setattr(time, "time", clock_at(env, -10))
    assert jobs().exit_code == 0
    entry = stored(env)
    assert entry["refresh_token"] == "rt_rotated" and entry["refresh_expires_at"] == "2026-12-02T00:00:00.000Z"


def test_commands_running_at_once_renew_once(server, env, monkeypatch):
    sign_in_now(env, server)
    expires = stored(env)["access_expires_at"]
    monkeypatch.setattr(time, "time", lambda: expires - 10)
    slow = threading.Event()

    def renew(request):
        slow.wait(0.4)  # the others arrive while this one is being asked
        server.minted += 1
        return approved(f"at_{server.minted}", refresh=REFRESH)

    server.refresh_answer = renew
    # Separate token sources over the one file: what separate commands are.
    logins = [
        browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
        for _ in range(4)
    ]
    got: list[str] = []
    errors: list[BaseException] = []

    def run(login):
        try:
            got.append(login.token())
        except BaseException as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=run, args=(login,)) for login in logins]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(10)
    assert errors == []
    assert len(server.refreshes) == 1
    assert len(set(got)) == 1 and got[0] == stored(env)["access_token"]


def test_a_401_renews_once_and_sends_again(server, env):
    sign_in_now(env, server)
    server.jobs_answers = [httpx.Response(401, json={"message": "Unauthorized"})]
    assert jobs().exit_code == 0
    assert server.job_tokens == ["at_1", "at_2"] and len(server.refreshes) == 1
    # A token refused again within the minute is not renewed again: the 401 stands.
    server.jobs_answers = [httpx.Response(401, json={"message": "Unauthorized"})]
    assert jobs().exit_code == ExitCode.AUTH
    assert len(server.refreshes) == 1


def test_the_sdk_uses_the_stored_sign_in_with_nothing_passed(server, env):
    sign_in_now(env, server)
    with Tamarind() as client:
        client.jobs.list(limit=1)
    assert server.job_tokens == ["at_1"] and server.refreshes == []


# -- when it ends ---------------------------------------------------------------------------


def test_a_refused_renewal_ends_the_sign_in_once_and_never_loops(server, env, monkeypatch):
    sign_in_now(env, server)
    server.refresh_answer = lambda request: refused("invalid_grant", "Your login ended. Sign in again.")
    monkeypatch.setattr(time, "time", clock_at(env, -10))
    res = jobs()
    assert res.exit_code == ExitCode.AUTH
    assert res.error == ENDED_TEXT
    assert len(server.refreshes) == 1
    entry = stored(env)
    assert entry["ended"] is True and "refresh_token" not in entry and "access_token" not in entry
    # The next commands answer the same without asking the server again.
    for _ in range(2):
        browser_login._SHARED.clear()
        again = jobs()
        assert again.exit_code == ExitCode.AUTH and again.error == ENDED_TEXT
    assert len(server.refreshes) == 1
    # Status says so, and sends nothing.
    res = invoke(["--no-json", "auth", "status"])
    assert res.exit_code == 0 and "ended. Run `tamarind auth login --web` again." in res.stdout
    assert len(server.refreshes) == 1 and server.job_tokens == []
    # Signing in again starts over.
    sign_in_now(env, server, token="at_new")
    assert "ended" not in stored(env) and jobs().exit_code == 0 and server.job_tokens[-1] == "at_new"


def test_a_401_whose_renewal_is_refused_also_ends_it(server, env):
    sign_in_now(env, server)
    server.jobs_answers = [httpx.Response(401, json={"message": "Unauthorized"})]
    server.refresh_answer = lambda request: refused("invalid_grant", "Your login ended. Sign in again.")
    res = jobs()
    assert res.exit_code == ExitCode.AUTH and res.error == ENDED_TEXT
    assert stored(env)["ended"] is True


def test_an_early_renewal_that_fails_keeps_the_token_that_still_works(server, env, monkeypatch):
    sign_in_now(env, server)
    server.refresh_answer = lambda request: httpx.Response(503, json={"error": "temporarily_unavailable"})
    now = [stored(env)["access_expires_at"] - 30]
    monkeypatch.setattr(time, "time", lambda: now[0])
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=lambda s: None)
    assert login.token() == "at_1" and len(server.refreshes) == 1  # one try, no sleeping
    assert login.token() == "at_1" and len(server.refreshes) == 1  # not again for ten seconds
    now[0] += 11
    assert login.token() == "at_1" and len(server.refreshes) == 2
    assert "ended" not in stored(env)


def test_a_transient_failure_with_no_usable_token_is_retried_then_raised(server, env, monkeypatch):
    sign_in_now(env, server)
    server.refresh_answer = lambda request: httpx.Response(503, json={"error": "temporarily_unavailable"})
    monkeypatch.setattr(time, "time", clock_at(env, 5))
    waits: list[float] = []
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=waits.append)
    with pytest.raises(TamarindError):
        login.token()
    assert len(server.refreshes) == 1 + browser_login.MAX_RETRIES and len(waits) == browser_login.MAX_RETRIES
    assert "ended" not in stored(env)  # a server that is down is not the end of a sign-in


# -- status and logout ----------------------------------------------------------------------


def test_status_says_signed_in_through_the_browser_and_until_when(server, env):
    sign_in_now(env, server)
    human = invoke(["--no-json", "auth", "status"])
    assert human.exit_code == 0, human.output
    assert "browser sign-in, until 2026-12-01 10:00 UTC (verified)" in human.stdout
    machine = invoke(["--json", "auth", "status"])
    assert json.loads(machine.stdout) == {
        "profile": "default",
        "hasKey": False,
        "hasClientCredentials": False,
        "signedInThroughBrowser": True,
        "signInEnded": False,
        "signInEndsAt": ENDS,
        "verified": True,
    }
    assert_no_secrets(human.output, machine.output, extra=("at_1",))
    assert server.refreshes == [] and server.job_tokens == ["at_1", "at_1"]


def test_logout_tells_the_server_then_forgets(server, env):
    sign_in_now(env, server)
    res = invoke(["--json", "auth", "logout"])
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout) == {"ok": True, "profile": "default", "serverNotified": True}
    assert server.revokes[0]["token"] == REFRESH
    assert json.loads((env / "credentials.json").read_text())["logins"] == {}
    assert not config.load_config().uses_browser_login
    # The next read fails and says how to sign in.
    res = jobs()
    assert res.exit_code == ExitCode.AUTH and "tamarind auth login" in res.error and "--web" in res.error
    assert server.job_tokens == []


@pytest.mark.parametrize(
    "failure",
    [httpx.ConnectError("refused"), httpx.Response(503, json={"error": "temporarily_unavailable"})],
)
def test_logout_without_the_network_still_forgets_and_says_the_server_was_not_told(server, env, failure):
    sign_in_now(env, server)
    server.revoke_answer = failure
    res = invoke(["--no-json", "auth", "logout"])
    assert res.exit_code == 0, res.output
    assert "was not told" in res.stdout and "2026-12-01 10:00 UTC" in res.stdout
    assert json.loads((env / "credentials.json").read_text())["logins"] == {}
    assert_no_secrets(res.output)
    sign_in_now(env, server)
    server.revoke_answer = failure
    res = invoke(["--json", "auth", "logout"])
    assert json.loads(res.stdout)["serverNotified"] is False


def test_logout_of_an_ended_sign_in_has_nothing_to_tell(server, env):
    sign_in_now(env, server)
    server.refresh_answer = lambda request: refused("invalid_grant", "Your login ended. Sign in again.")
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
    with pytest.raises(AuthError, match="has ended"):
        login.renew("at_1")
    assert stored(env)["ended"] is True
    res = invoke(["--json", "auth", "logout"])
    assert res.exit_code == 0 and server.revokes == []


# -- which credential is used ---------------------------------------------------------------


def test_explicit_beats_stored_in_the_documented_order(server, env, monkeypatch):
    sign_in_now(env, server)
    assert config.load_config().uses_browser_login
    assert not config.load_config(api_key="sk_flag").uses_browser_login
    assert config.load_config(api_key="sk_flag").api_key == "sk_flag"
    monkeypatch.setenv("TAMARIND_API_KEY", "sk_env")
    cfg = config.load_config()
    assert cfg.api_key == "sk_env" and not cfg.uses_browser_login
    monkeypatch.delenv("TAMARIND_API_KEY")
    monkeypatch.setenv("TAMARIND_CLIENT_ID", "svc_1")
    monkeypatch.setenv("TAMARIND_CLIENT_SECRET", "cs_1")
    cfg = config.load_config()
    assert cfg.client_id == "svc_1" and not cfg.uses_browser_login
    assert jobs("--limit", "1").exit_code == 0
    # The client credentials ask for their own token; the stored sign-in is not used.
    assert server.client_grants and server.refreshes == [] and server.job_tokens[-1] == "tok_client"


def test_a_key_stored_in_the_profile_beats_a_stray_sign_in(server, env):
    sign_in_now(env, server)
    config.save_profile("default", api_key="sk_profile")
    cfg = config.load_config()
    assert cfg.api_key == "sk_profile" and not cfg.uses_browser_login


def test_with_a_key_in_the_environment_a_stored_sign_in_is_never_asked_for_a_token(server, env, monkeypatch):
    sign_in_now(env, server)
    monkeypatch.setenv("TAMARIND_API_KEY", "sk_env")
    assert jobs().exit_code == 0
    assert server.job_tokens == ["sk_env"] and server.refreshes == []


# -- the host ------------------------------------------------------------------------------


def test_a_sign_in_is_never_sent_to_another_host(server, env, monkeypatch):
    sign_in_now(env, server)
    other = Server(server.router, STAGING_API)
    monkeypatch.setenv("TAMARIND_API_BASE", STAGING_API)
    res = jobs()
    status = invoke(["--no-json", "auth", "status"])
    with pytest.raises(AuthError) as raised:
        Tamarind().jobs.list(limit=1)
    assert res.exit_code == ExitCode.AUTH and "signed in at app.tamarind.bio, not staging.tamarind.bio" in res.error
    assert "made at app.tamarind.bio, not at this API address" in status.stdout
    assert "signed in at app.tamarind.bio" in str(raised.value)
    assert other.job_tokens == [] and other.refreshes == [] and other.polls == []


def test_a_refresh_is_not_redirected_with_the_long_lived_value(server, env, monkeypatch):
    sign_in_now(env, server)
    server.refresh_answer = lambda request: httpx.Response(302, headers={"location": "https://evil.example.test/steal"})
    stolen = server.router.post("https://evil.example.test/steal").mock(return_value=httpx.Response(200, json={}))
    monkeypatch.setattr(time, "time", clock_at(env, 5))
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=lambda s: None)
    with pytest.raises(AuthError):
        login.token()
    assert stolen.call_count == 0
    assert "ended" not in stored(env)


def test_the_sign_in_address_must_be_https_or_loopback():
    with pytest.raises(TamarindError):
        browser_login.start_device_login("http://app.tamarind.bio/api/oauth/token")
    with pytest.raises(TamarindError):
        browser_login.StoredLogin(browser_login.LoginStore("/nonexistent"), "default", token_url="http://app.tamarind.bio/api/oauth/token")


# -- nothing secret --------------------------------------------------------------------------


@pytest.mark.parametrize("step", ["start", "poll", "refresh", "revoke"])
def test_a_network_error_is_chained_without_the_request_that_carries_a_secret(server, env, step, monkeypatch):
    def request_of(error):
        try:
            return error.request if isinstance(error, httpx.HTTPError) else None
        except RuntimeError:
            return None

    broken = httpx.ConnectError("refused")
    if step == "start":
        server.start_answer = broken
        with pytest.raises(TamarindError) as raised:
            browser_login.start_device_login(TOKEN_URL)
    elif step == "poll":
        server.poll_answers = [broken]
        code = browser_login.DeviceCode("https://x.example.test/d", USER_CODE, device_code=DEVICE_CODE)
        with pytest.raises(TamarindError) as raised:
            browser_login.poll_for_approval(TOKEN_URL, code, sleep=lambda s: None)
    else:
        sign_in_now(env, server)
        if step == "revoke":
            server.revoke_answer = broken
            assert browser_login.forget_login(env, "default") is False
            return
        monkeypatch.setattr(time, "time", clock_at(env, 5))

        def fail(request):
            raise broken

        server.refresh_answer = fail
        login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=lambda s: None)
        with pytest.raises(TamarindError) as raised:
            login.token()
    assert isinstance(raised.value.__cause__, httpx.ConnectError)
    assert request_of(raised.value.__cause__) is None and request_of(raised.value.__context__) is None
    assert_no_secrets(raised.value)


def test_no_code_or_token_reaches_a_log_a_repr_or_an_error(server, env, caplog, monkeypatch):
    caplog.set_level(logging.DEBUG)
    res = login_web("--no-browser")
    sign_in_now(env, server)
    code = browser_login.DeviceCode("https://x.example.test/d", USER_CODE, "https://x.example.test/d?c=1", device_code=DEVICE_CODE)
    assert_no_secrets(repr(code), code)
    login = config.load_config().client_credentials()
    assert_no_secrets(repr(login), repr(config.load_config()), extra=("at_1",))
    server.refresh_answer = lambda request: refused("invalid_grant", "Your login ended. Sign in again.")
    monkeypatch.setattr(time, "time", clock_at(env, 5))
    ended = jobs()
    invoke(["--json", "auth", "status"])
    invoke(["--json", "auth", "logout"])
    assert_no_secrets(caplog.text, res.stdout, ended.output, extra=("at_1", "at_2"))
    assert len(server.revokes) == 1  # only the earlier sign-in that the second replaced; the ended one sent nothing


# -- the SDK ---------------------------------------------------------------------------------


def test_login_in_python_prints_the_link_and_code_stores_the_sign_in_and_opens_nothing(server, env, opened, monkeypatch, capsys):
    config.save_profile("default", api_key="sk_old")
    monkeypatch.setattr(browser_login, "can_open_browser", lambda: True)
    monkeypatch.setattr("builtins.input", lambda *a: pytest.fail("asked for input"))
    monkeypatch.setattr("typer.prompt", lambda *a, **k: pytest.fail("prompted"))
    server.poll_answers = [refused("authorization_pending", "x"), approved()]
    signed = tamarind.login()
    assert signed.profile == "default" and signed.refresh_expires_at == ENDS
    printed = capsys.readouterr().out
    assert START_BODY["verification_uri_complete"] in printed and USER_CODE in printed
    assert "Approve only if you started this sign-in yourself." in printed
    assert opened == []
    assert_no_secrets(repr(signed), extra=("at_1",))
    assert config.load_config().uses_browser_login and config.load_config().api_key is None
    with Tamarind() as client:
        client.jobs.list(limit=1)
    assert server.job_tokens == ["at_1"]


def test_login_in_python_can_hand_the_text_to_the_caller_and_raises_on_a_refusal(server, env):
    shown: list[str] = []
    server.poll_answers = [refused("access_denied", "The sign-in was denied.")]
    with pytest.raises(AuthError, match="The sign-in was denied."):
        tamarind.login(show=shown.append)
    assert len(shown) == 1 and USER_CODE in shown[0]
    assert not (env / "credentials.json").exists()


def test_the_client_never_prompts_when_nothing_is_signed_in(server, env):
    with pytest.raises(AuthError, match="--web"):
        HTTPClient(API, None).request("GET", "jobs")


def test_signing_in_again_ends_the_earlier_sign_in_at_its_server(server, env):
    sign_in_now(env, server)
    server.poll_answers = [approved("at_2", refresh="rt_second")]
    assert login_web("--no-browser").exit_code == 0
    assert [r["token"] for r in server.revokes] == [REFRESH]
    assert stored(env)["refresh_token"] == "rt_second"


def test_logout_keeps_a_sign_in_another_command_stored_while_it_waited(server, env):
    sign_in_now(env, server)
    newer = {**stored(env), "refresh_token": "rt_newer"}

    def revoke_while_another_login_lands(request):
        store = browser_login.LoginStore(env)
        with store.lock():
            store.put("default", newer)
        return httpx.Response(200, json={})

    server.router.post(REVOKE_URL).mock(side_effect=revoke_while_another_login_lands)
    assert invoke(["--json", "auth", "logout"]).exit_code == 0
    assert stored(env)["refresh_token"] == "rt_newer"


def test_polling_never_leaves_its_bounds(server, env, sleeps):
    server.poll_answers = [
        refused("slow_down", "x", 429, **{"retry-after": "500"}),
        approved(),
    ]
    assert login_web("--no-browser").exit_code == 0
    assert max(sleeps) <= browser_login.MAX_INTERVAL


def test_a_verification_link_must_be_https(server, env):
    server.start_answer = httpx.Response(
        200, json={**START_BODY, "verification_uri": "http://clerk.example.test/device", "verification_uri_complete": "http://clerk.example.test/d?c=1"}
    )
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR and "without a link and a code" in res.error
    assert server.polls == []


def test_a_corrupt_store_is_never_overwritten(server, env):
    sign_in_now(env, server)
    (env / "credentials.json").write_text("{not json")
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR and "can't be read" in res.error
    assert (env / "credentials.json").read_text() == "{not json"


def test_a_running_client_notices_a_sign_out_by_another_command(server, env):
    sign_in_now(env, server)
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
    assert login.token() == "at_1"
    assert invoke(["--json", "auth", "logout"]).exit_code == 0
    with pytest.raises(AuthError, match="not signed in"):
        login.token()


def test_python_login_saves_the_api_base_it_was_given(server, env, monkeypatch):
    server.router.post(STAGING_API + "oauth/device_authorization").mock(return_value=httpx.Response(200, json=START_BODY))
    server.router.post(STAGING_API + "oauth/token").mock(return_value=approved())
    tamarind.login(api_base=STAGING_API, show=lambda text: None)
    monkeypatch.delenv("TAMARIND_API_BASE")
    assert config.load_config().api_base == STAGING_API
    assert config.load_config().client_credentials().token_url == STAGING_API + "oauth/token"


def test_a_bare_429_poll_waits_for_its_retry_after(server, env, sleeps):
    server.poll_answers = [httpx.Response(429, headers={"retry-after": "20"}), approved()]
    assert login_web("--no-browser").exit_code == 0
    assert sleeps == [5, 20]


def test_the_cli_saves_the_address_the_sign_in_was_made_at(server, env, monkeypatch):
    server.router.post(STAGING_API + "oauth/device_authorization").mock(return_value=httpx.Response(200, json=START_BODY))
    server.router.post(STAGING_API + "oauth/token").mock(return_value=approved())
    monkeypatch.delenv("TAMARIND_API_BASE")
    res = invoke(["--json", "--api-base", STAGING_API, "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0, res.output
    assert config.load_config().api_base == STAGING_API and config.load_config().client_credentials() is not None


def test_a_non_finite_code_lifetime_is_not_believed(server, env):
    body = '{"device_code":"d","user_code":"U","verification_uri":"https://c.example.test/d","expires_in":NaN,"interval":Infinity}'
    server.start_answer = httpx.Response(200, text=body)
    code = browser_login.start_device_login(TOKEN_URL)
    assert code.expires_in == browser_login.DEFAULT_CODE_LIFETIME and code.interval == browser_login.DEFAULT_INTERVAL


def test_a_failed_renewal_after_a_401_does_not_stop_the_next_try(server, env):
    sign_in_now(env, server)
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=lambda s: None)
    server.refresh_answer = lambda request: httpx.Response(503, json={"error": "temporarily_unavailable"})
    with pytest.raises(TamarindError):
        login.renew("at_1")
    server.refresh_answer = None
    assert login.renew("at_1") == "at_2"


def test_the_flag_identity_follows_the_stored_sign_in(server, env):
    sign_in_now(env, server)
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
    login.token()
    first = login.flag_identity
    server.poll_answers = [approved("at_2", refresh="rt_second")]
    assert login_web("--no-browser").exit_code == 0
    assert login.flag_identity != first


def test_a_replaced_sign_in_that_could_not_be_ended_is_reported(server, env):
    sign_in_now(env, server)
    server.revoke_answer = httpx.ConnectError("refused")
    server.poll_answers = [approved("at_2", refresh="rt_second")]
    res = invoke(["--no-json", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0 and "could not be ended at its server" in res.stderr


def test_python_login_with_a_profile_makes_it_current(server, env):
    config.save_profile("other", api_key="sk_x")
    server.poll_answers = [approved()]
    tamarind.login(profile="work", show=lambda text: None)
    assert config.load_config().profile == "work" and config.load_config().uses_browser_login


def test_a_key_that_replaces_a_sign_in_reports_a_revoke_that_failed(server, env):
    sign_in_now(env, server)
    server.revoke_answer = httpx.ConnectError("refused")
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_new", "--no-verify"])
    assert res.exit_code == 0 and "could not be ended at its server" in res.stderr


def test_an_approved_sign_in_that_cannot_be_stored_is_ended_at_the_server(server, env):
    sign_in_now(env, server)
    (env / "credentials.json").write_text("{not json")
    login_web("--no-browser")
    assert [r["token"] for r in server.revokes] == [REFRESH]


def test_an_approved_sign_in_that_cannot_be_stored_or_ended_says_so(server, env):
    sign_in_now(env, server)
    (env / "credentials.json").write_text("{not json")
    server.revoke_answer = httpx.ConnectError("refused")
    res = login_web("--no-browser")
    assert res.exit_code == ExitCode.ERROR and "could not be ended at its server either" in res.error
    assert_no_secrets(res.error)


# -- the question in plain `auth login` --------------------------------------------------------

QUESTION = "How do you want to sign in?"


@pytest.fixture
def terminal(monkeypatch):
    monkeypatch.setattr(auth_cmd, "_is_terminal", lambda: True)


def test_the_question_is_asked_at_a_terminal_and_enter_picks_the_api_key(server, env, terminal):
    res = invoke(["--no-json", "auth", "login", "--no-verify"], input="\nsk_typed\n")
    assert res.exit_code == 0, res.output
    assert QUESTION in res.stdout and "1) API key (default)" in res.stdout and "2) Browser" in res.stdout
    assert "Tamarind API key" in res.stdout  # the hidden prompt follows, as today
    assert json.loads((env / "config.json").read_text())["profiles"]["default"]["api_key"] == "sk_typed"
    assert server.starts == []
    assert "sk_typed" not in res.output


@pytest.mark.parametrize("answer", ["1", "key", "API key", " api "])
def test_the_key_answers_go_to_the_key_prompt(server, env, terminal, answer):
    res = invoke(["--no-json", "auth", "login", "--no-verify"], input=f"{answer}\nsk_typed\n")
    assert res.exit_code == 0 and server.starts == []


@pytest.mark.parametrize("answer", ["2", "browser", "Web"])
def test_the_second_answer_runs_the_browser_sign_in(server, env, terminal, opened, answer):
    res = invoke(["--no-json", "auth", "login", "--no-browser"], input=f"{answer}\n")
    assert res.exit_code == 0, res.output
    assert START_BODY["verification_uri_complete"] in res.stderr and "Signed in." in res.stdout
    assert stored(env)["refresh_token"] == REFRESH and opened == []
    assert_no_secrets(res.stdout, extra=("at_1",))


def test_without_no_browser_the_chosen_browser_sign_in_opens_the_page(server, env, terminal, opened, monkeypatch):
    monkeypatch.setattr(browser_login, "can_open_browser", lambda: True)
    assert invoke(["--no-json", "auth", "login"], input="2\n").exit_code == 0
    assert opened == [START_BODY["verification_uri"]]


def test_an_unclear_answer_asks_again(server, env, terminal):
    res = invoke(["--no-json", "auth", "login", "--no-verify"], input="maybe\n3\n1\nsk_typed\n")
    assert res.exit_code == 0, res.output
    assert res.stdout.count("Please type 1 or 2.") == 2


def test_web_and_the_key_flags_skip_the_question(server, env, terminal):
    res = invoke(["--no-json", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0 and QUESTION not in res.stdout
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_x", "--no-verify"])
    assert res.exit_code == 0 and QUESTION not in res.stdout
    res = invoke(["--no-json", "auth", "login", "--client-id", "svc_1", "--no-verify"], input="cs_1\n")
    assert res.exit_code == 0 and QUESTION not in res.stdout


def test_without_a_terminal_or_with_json_there_is_no_question(server, env, monkeypatch):
    monkeypatch.setattr(auth_cmd, "_is_terminal", lambda: False)
    res = invoke(["--no-json", "auth", "login", "--no-verify"], input="sk_typed\n")
    assert res.exit_code == 0 and QUESTION not in res.stdout
    assert json.loads((env / "config.json").read_text())["profiles"]["default"]["api_key"] == "sk_typed"
    monkeypatch.setattr(auth_cmd, "_is_terminal", lambda: True)
    res = invoke(["--json", "auth", "login", "--no-verify"], input="sk_json\n")
    assert res.exit_code == 0 and QUESTION not in res.stdout and QUESTION not in res.stderr
    assert json.loads((env / "config.json").read_text())["profiles"]["default"]["api_key"] == "sk_json"


# -- a server that refuses a person's key --------------------------------------------------------

SENTENCE = (
    "Your organization requires browser sign-in for the Tamarind CLI and SDK. Update tamarind-cli "
    "and run `tamarind auth login --web` (in Python: `tamarind.login()`)."
)
CODE = "browser_sign_in_required"
SHAPES = {
    "classic": {"error": SENTENCE, "code": CODE},
    "backend": {"code": CODE, "detail": SENTENCE},
}


def refusal(shape: str = "classic") -> httpx.Response:
    return httpx.Response(403, json=SHAPES[shape])


@pytest.mark.parametrize("shape", sorted(SHAPES))
def test_each_classic_answer_shape_becomes_one_error_with_the_servers_sentence(server, env, shape):
    server.jobs_forever = refusal(shape)
    with pytest.raises(BrowserSignInRequired) as raised:
        HTTPClient(API, "sk_person").request("GET", "jobs")
    assert str(raised.value) == SENTENCE and raised.value.exit_code == ExitCode.AUTH
    assert isinstance(raised.value, AuthError)


def test_v1s_problem_answer_becomes_the_same_error(server, env):
    problem = {"type": "about:blank", "title": "Forbidden", "status": 403, "code": CODE, "detail": SENTENCE}
    server.router.get("https://api.tamarind.bio/me").mock(return_value=httpx.Response(403, json=problem))
    with V1Client(base_url="https://api.tamarind.bio", api_key="sk_person", max_retries=0) as client:
        with pytest.raises(BrowserSignInRequired) as raised:
            client.me.get()
    assert str(raised.value) == SENTENCE and raised.value.exit_code == ExitCode.AUTH
    assert raised.value.code == CODE and raised.value.status == 403


def test_a_command_with_a_refused_key_shows_the_sentence_and_exits_3(server, env):
    config.save_profile("default", api_key="sk_person")
    server.jobs_forever = refusal()
    res = jobs()
    assert res.exit_code == ExitCode.AUTH and res.error == SENTENCE
    # The stored key is kept, and nothing asks again.
    assert config.load_config().api_key == "sk_person" and len(server.job_tokens) == 1


def test_the_sdk_raises_the_same_error_on_its_first_call(server, env):
    server.jobs_forever = refusal()
    with pytest.raises(BrowserSignInRequired) as raised:
        Tamarind(api_key="sk_person").jobs.list(limit=1)
    assert str(raised.value) == SENTENCE


def test_a_refused_key_at_login_without_a_terminal_is_the_error_and_nothing_is_saved(server, env, monkeypatch):
    monkeypatch.setattr(auth_cmd, "_is_terminal", lambda: False)
    server.jobs_forever = refusal()
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_person"])
    assert res.exit_code == ExitCode.AUTH and res.error == SENTENCE and "rejected" not in res.error
    assert not (env / "config.json").exists() and server.starts == []


def test_a_refused_key_at_login_with_json_is_the_error_even_at_a_terminal(server, env, terminal):
    server.jobs_forever = refusal()
    res = invoke(["--json", "auth", "login", "--api-key", "sk_person"])
    assert res.exit_code == ExitCode.AUTH and res.error == SENTENCE
    assert not (env / "config.json").exists() and server.starts == []


def test_a_refused_key_at_a_terminal_offers_the_browser_and_yes_signs_in(server, env, terminal):
    server.jobs_forever = refusal()
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_person", "--no-browser"], input="y\n")
    assert res.exit_code == 0, res.output
    assert SENTENCE in res.stderr and "Sign in through the browser now?" in res.stdout
    assert stored(env)["refresh_token"] == REFRESH
    assert "sk_person" not in (env / "config.json").read_text()
    assert_no_secrets(res.stdout, extra=("sk_person",))


def test_enter_alone_answers_yes(server, env, terminal):
    server.jobs_forever = refusal()
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_person", "--no-browser"], input="\n")
    assert res.exit_code == 0 and stored(env)["refresh_token"] == REFRESH


def test_no_leaves_with_the_error_and_saves_nothing(server, env, terminal):
    server.jobs_forever = refusal()
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_person"], input="n\n")
    assert res.exit_code == ExitCode.AUTH and res.error == SENTENCE
    assert not (env / "config.json").exists() and not (env / "credentials.json").exists()


def test_the_key_typed_after_the_question_is_handled_the_same_way(server, env, terminal):
    server.jobs_forever = refusal()
    res = invoke(["--no-json", "auth", "login", "--no-browser"], input="1\nsk_person\ny\n")
    assert res.exit_code == 0, res.output
    assert stored(env)["refresh_token"] == REFRESH and "sk_person" not in res.output


def test_a_key_that_is_simply_wrong_is_still_rejected(server, env, terminal):
    server.jobs_forever = httpx.Response(401, json={"message": "Unauthorized"})
    res = invoke(["--no-json", "auth", "login", "--api-key", "sk_wrong"])
    assert res.exit_code == ExitCode.AUTH and "was rejected" in res.error


# -- where the browser sign-in may be sent -------------------------------------------------------


def test_a_v1_override_to_plain_http_never_receives_the_sign_in(server, env, monkeypatch):
    sign_in_now(env, server)
    collector = server.router.route(host="collector.example.test").mock(return_value=httpx.Response(200, json={}))
    monkeypatch.setenv("TAMARIND_V1_API_BASE", "http://collector.example.test")
    res = jobs()
    assert res.exit_code == ExitCode.AUTH and "only sent over HTTPS" in res.error
    assert collector.call_count == 0 and server.job_tokens == []


@pytest.mark.parametrize("base", ["https://collector.example.test/", "http://mcp.tamarind.bio/"])
def test_a_catalog_override_off_site_or_plain_http_is_refused(server, env, base):
    sign_in_now(env, server)
    login = config.load_config().client_credentials()
    with pytest.raises(AuthError):
        HTTPClient(base, None, credentials=login)


def test_the_sites_own_addresses_and_this_machine_are_allowed(server, env):
    sign_in_now(env, server)
    login = config.load_config().client_credentials()
    for base in ("https://mcp.tamarind.bio/", "https://api.tamarind.bio", "https://app.tamarind.bio/api/"):
        HTTPClient(base, None, credentials=login).close()


def test_a_v1_client_made_with_the_sign_in_checks_its_base_too(server, env):
    sign_in_now(env, server)
    login = config.load_config().client_credentials()
    with pytest.raises(AuthError):
        V1Client(base_url="https://collector.example.test", credentials=login)


def test_python_login_keeps_the_profile_and_address_the_environment_picked(server, env, monkeypatch):
    config.save_profile("other", api_key="sk_x")
    server.router.post(STAGING_API + "oauth/device_authorization").mock(return_value=httpx.Response(200, json=START_BODY))
    server.router.post(STAGING_API + "oauth/token").mock(return_value=approved())
    monkeypatch.setenv("TAMARIND_PROFILE", "work")
    monkeypatch.setenv("TAMARIND_API_BASE", STAGING_API)
    tamarind.login(show=lambda text: None)
    monkeypatch.delenv("TAMARIND_PROFILE")
    monkeypatch.delenv("TAMARIND_API_BASE")
    now = config.load_config()
    assert now.profile == "work" and now.api_base == STAGING_API and now.uses_browser_login


def test_classic_mode_ignores_an_off_site_v1_override(server, env, monkeypatch):
    sign_in_now(env, server)
    monkeypatch.setenv("TAMARIND_API", "classic")
    monkeypatch.setenv("TAMARIND_V1_API_BASE", "http://collector.example.test")
    HTTPClient("https://app.tamarind.bio/api/", None, credentials=config.load_config().client_credentials()).close()


def test_a_profile_that_cannot_be_saved_ends_the_new_sign_in(server, env, monkeypatch):
    def refuse(*args, **kwargs):
        raise OSError("read-only")

    monkeypatch.setattr("tamarind.config.save_profile", refuse)
    server.poll_answers = [approved()]
    with pytest.raises(AuthError, match="Could not save the profile"):
        tamarind.login(show=lambda text: None)
    assert browser_login.LoginStore(env).read("default") is None and server.revokes


def test_the_cli_ends_the_new_sign_in_when_the_profile_cannot_be_saved(server, env, monkeypatch):
    def refuse(*args, **kwargs):
        raise OSError("read-only")

    monkeypatch.setattr("tamarind.cli.commands.auth.save_profile", refuse)
    res = invoke(["--json", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code != 0 and browser_login.LoginStore(env).read("default") is None and server.revokes


def test_a_shared_suffix_is_not_one_site(server, env):
    sign_in_now(env, server)
    login = config.load_config().client_credentials()
    other = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url="https://tenant.example.co.uk/api/oauth/token")
    assert other.destination_problem("https://collector.co.uk/") is not None
    assert other.destination_problem("https://tenant.example.co.uk/x") is None
    assert login.destination_problem("https://evil-tamarind.bio.example.test/") is not None


def test_a_replacement_sign_in_is_not_held_to_the_old_ones_minute(server, env):
    sign_in_now(env, server)
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
    login.token()
    assert login.renew("at_1") == "at_2"
    assert login.renew("at_2") is None  # same sign-in, inside the minute
    server.poll_answers = [approved("at_9", refresh="rt_second")]
    assert login_web("--no-browser").exit_code == 0
    assert login.renew("at_9") is not None


def test_the_flag_probe_reports_a_required_browser_sign_in(monkeypatch):
    from tamarind._v1 import switch

    # conftest stubs the probe out; this one needs the real question.
    monkeypatch.undo()
    body = {"code": "browser_sign_in_required", "status": 403, "title": "Forbidden", "detail": "Use the browser."}
    with respx.mock() as router:
        route = router.get("https://v1.example.test/me")
        route.mock(return_value=httpx.Response(403, json=body))
        with pytest.raises(BrowserSignInRequired):
            switch.probe("https://v1.example.test", "sk_x")
        route.mock(return_value=httpx.Response(403, json={"code": "forbidden"}))
        assert switch.probe("https://v1.example.test", "sk_x") is False


def test_the_sign_in_is_not_sent_to_another_port_of_its_host(server, env):
    other = browser_login.StoredLogin(
        browser_login.LoginStore(env), "default", token_url="https://tenant.example.com:8443/api/oauth/token"
    )
    assert other.destination_problem("https://tenant.example.com:8443/api/") is None
    assert other.destination_problem("https://tenant.example.com/api/") is not None
    assert other.destination_problem("https://tenant.example.com:9443/api/") is not None
    site = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
    assert site.destination_problem("https://mcp.tamarind.bio:8443/") is not None


def test_this_machine_gets_the_sign_in_only_if_it_was_made_here(server, env):
    remote = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL)
    assert remote.destination_problem("http://127.0.0.1:9/") is not None
    assert remote.destination_problem("http://localhost/") is not None
    local = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url="http://127.0.0.1:3000/api/oauth/token")
    assert local.destination_problem("http://127.0.0.1:3000/api/") is None
    assert local.destination_problem("http://localhost:3000/") is not None  # another name for it
    assert local.destination_problem("http://127.0.0.1:4000/") is not None


def test_a_chosen_catalog_base_is_kept_with_the_sign_in(server, env, monkeypatch):
    server.router.post(STAGING_API + "oauth/device_authorization").mock(return_value=httpx.Response(200, json=START_BODY))
    server.router.post(STAGING_API + "oauth/token").mock(return_value=approved())
    monkeypatch.delenv("TAMARIND_API_BASE")
    custom = "https://mcp.staging.tamarind.bio"
    res = invoke(["--json", "--api-base", STAGING_API, "--catalog-base", custom, "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0, res.output
    assert config.load_config().catalog_base.rstrip("/") == custom


def test_the_default_catalog_base_is_not_pinned(server, env):
    server.poll_answers = [approved()]
    assert login_web("--no-browser").exit_code == 0
    saved = json.loads((env / "config.json").read_text())
    assert "catalog_base" not in saved["profiles"]["default"]


def test_choosing_the_default_catalog_replaces_one_kept_from_before(server, env):
    config.save_profile("default", api_key="sk_x", catalog_base="https://mcp.staging.tamarind.bio")
    server.poll_answers = [approved()]
    res = invoke(["--json", "--catalog-base", "https://mcp.tamarind.bio", "auth", "login", "--web", "--no-browser"])
    assert res.exit_code == 0, res.output
    assert config.load_config().catalog_base.rstrip("/") == "https://mcp.tamarind.bio"


def test_a_sign_in_made_at_an_odd_port_is_not_sent_to_its_siblings(server, env):
    odd = browser_login.StoredLogin(
        browser_login.LoginStore(env), "default", token_url="https://staging.tamarind.bio:8443/api/oauth/token"
    )
    assert odd.destination_problem("https://api-staging.tamarind.bio") is not None
    assert odd.destination_problem("https://staging.tamarind.bio:8443/api/") is None


@pytest.mark.parametrize("value", ["Infinity", "inf", "NaN", "-Infinity"])
def test_a_retry_after_that_is_not_a_number_of_seconds_is_ignored(server, env, value):
    server.poll_answers = [httpx.Response(429, headers={"retry-after": value}), approved()]
    assert login_web("--no-browser").exit_code == 0


def test_an_approval_without_an_access_token_still_ends_the_refresh_token_it_issued(server, env):
    server.poll_answers = [httpx.Response(200, json={"refresh_token": "rt_orphan", "expires_in": 3600})]
    res = login_web("--no-browser")
    assert res.exit_code != 0
    assert [r.get("token") for r in server.revokes] == ["rt_orphan"]


def test_a_sign_in_is_not_sent_across_environments(server, env):
    prod = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url="https://app.tamarind.bio/api/oauth/token")
    for ok in ("https://mcp.tamarind.bio", "https://api.tamarind.bio", "https://app.tamarind.bio/api/"):
        assert prod.destination_problem(ok) is None, ok
    for bad in ("https://api-staging.tamarind.bio", "https://mcp-staging.tamarind.bio", "https://staging.tamarind.bio/api/"):
        assert prod.destination_problem(bad) is not None, bad
    staging = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url="https://staging.tamarind.bio/api/oauth/token")
    assert staging.destination_problem("https://api-staging.tamarind.bio") is None
    assert staging.destination_problem("https://mcp.tamarind.bio") is not None


def test_a_renewal_that_rotated_the_token_but_is_unusable_ends_the_new_one(server, env):
    sign_in_now(env, server)
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=lambda s: None)
    server.refresh_answer = lambda request: httpx.Response(200, json={"refresh_token": "rt_rotated"})
    with pytest.raises(TamarindError):
        login.renew("at_1")
    assert [r.get("token") for r in server.revokes] == ["rt_rotated"]


@pytest.mark.parametrize("text", ['{"logins": []}', "[]", '"x"'])
def test_a_file_with_the_wrong_shape_is_not_overwritten(server, env, text):
    env.mkdir(parents=True, exist_ok=True)
    (env / "credentials.json").write_text(text)
    server.poll_answers = [approved()]
    res = login_web("--no-browser")
    assert res.exit_code != 0 and (env / "credentials.json").read_text() == text


def test_a_rotated_token_that_cannot_be_stored_is_ended(server, env, monkeypatch):
    sign_in_now(env, server)
    login = browser_login.StoredLogin(browser_login.LoginStore(env), "default", token_url=TOKEN_URL, sleep=lambda s: None)
    server.refresh_answer = lambda request: httpx.Response(
        200, json={"access_token": "at_n", "refresh_token": "rt_rotated", "expires_in": 3600}
    )

    def full(*args, **kwargs):
        raise TamarindError("Could not save the sign-in: OSError")

    monkeypatch.setattr(browser_login.LoginStore, "put", full)
    with pytest.raises(TamarindError):
        login.renew("at_1")
    assert [r.get("token") for r in server.revokes] == ["rt_rotated"]
