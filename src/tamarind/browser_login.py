"""Signing in through the browser: ``tamarind auth login --web`` and :func:`tamarind.login`.

A person starts the sign-in, gets a link and a code, and approves it in the browser, signed in
as they normally sign in to Tamarind (their password, Google, or their company's single
sign-on where the organization uses it): the OAuth 2.0 device authorization grant, RFC 8628.
The server answers with a one-hour access token and a long-lived value that renews it, the
``refresh_token`` (RFC 6749 section 6), and says when the person must sign in again
(``refresh_expires_at``, set by their organization's admin).

:class:`StoredLogin` is what a profile signed in this way hands to every request, in the
place of a key: the same two calls as :class:`~tamarind.oauth.ClientCredentials`, so
``http.py`` and ``_v1/`` carry it unchanged. It differs in one way. A command is a new
process, and each renewal makes the server record another live token for the login, so the
one-hour token is kept in a file (``credentials.json`` in the config directory, readable by
the user alone) and reused by every command until a minute before it runs out. A renewal
takes a lock on a second file first, and looks at the first again once it holds it, so
commands running at once renew once.

When the server refuses a renewal (``invalid_grant``), the sign-in is over: the period
ended, the admin switched it off, the person left, or they signed out elsewhere. The stored
values are dropped, the entry is marked ended and nothing asks the server again until the
person signs in anew.

Neither a token, the device code nor the user code is ever logged, put in an error or in a
``repr``. A token is only sent to the address the sign-in was made at, and no request here
follows a redirect.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import socket
import sys
import threading
import time
import uuid
import webbrowser
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx

from .attribution import client_headers
from .errors import APIError, AuthError, RateLimitError, TamarindError, UsageError
from .oauth import _oauth_error, token_url_for

CLIENT_ID = "tamarind-cli"
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"
CREDENTIALS_FILE = "credentials.json"
LOCK_FILE = "credentials.lock"

ENDED_MESSAGE = "Your Tamarind sign-in has ended. Run `tamarind auth login --web` again."
NOT_SIGNED_IN = "You are not signed in. Run `tamarind auth login --web`."

DEFAULT_TIMEOUT = 30.0
MAX_RETRIES = 3
# The token is renewed this long before it runs out (a request already sent with it still works).
RENEW_BEFORE = 60.0
# A token this close to running out is not sent; a failed early renewal is tried again after
# RETRY_EARLY_RENEWAL seconds, and a 401 renews at most once in RENEW_BEFORE seconds.
EXPIRY_SLACK = 5.0
RETRY_EARLY_RENEWAL = 10.0
_ASSUMED_LIFETIME = 300.0
MAX_WAIT = 120.0
# How long a command waits for another one that is renewing the sign-in.
LOCK_WAIT = 60.0
# Polling: the server's interval, slower on slow_down, never outside these.
DEFAULT_INTERVAL = 5.0
SLOW_DOWN_STEP = 5.0
MIN_INTERVAL = 1.0
MAX_INTERVAL = 60.0
DEFAULT_CODE_LIFETIME = 600.0
# Consecutive polls that may fail (network, 5xx) before the sign-in gives up.
MAX_POLL_FAILURES = 5
_LOOPBACK = {"localhost", "127.0.0.1", "::1"}


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


def _now() -> float:
    return time.time()


def _monotonic() -> float:
    return time.monotonic()


def sibling_url(token_url: str, name: str) -> str:
    """The OAuth address next to the token address (``.../oauth/token`` to ``.../oauth/revoke``)."""
    return token_url.rsplit("/", 1)[0] + "/" + name


def _require_https(url: str) -> None:
    parsed = httpx.URL(url)
    if parsed.scheme != "https" and parsed.host not in _LOOPBACK:
        raise UsageError(f"A sign-in is only sent over HTTPS, and the address is {url}.")


def _iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


# -- the stored sign-in ------------------------------------------------------------------


class LoginStore:
    """``credentials.json``: one entry per profile, mode 0600 in a directory made 0700.

    Written whole, by a temporary file made new (never through a link) and moved into
    place, so a reader sees the old file or the new one. Writers hold :meth:`lock`.
    """

    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.path = self.directory / CREDENTIALS_FILE

    def read(self, profile: str) -> dict[str, Any] | None:
        entry = self._read_all().get(profile)
        return entry if isinstance(entry, dict) else None

    def put(self, profile: str, entry: dict[str, Any] | None) -> None:
        """Set or (None) remove a profile's entry. Hold :meth:`lock`."""
        data = self._read_all(strict=True)
        if entry is None:
            data.pop(profile, None)
        else:
            data[profile] = entry
        self._write(data)

    @contextmanager
    def lock(self, wait: float = LOCK_WAIT) -> Iterator[None]:
        """One writer at a time, across processes. Waits up to ``wait`` seconds."""
        self._make_directory()
        flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(self.directory / LOCK_FILE, flags, 0o600)
        try:
            end = time.monotonic() + max(0.0, wait)
            while not _try_lock(descriptor):
                if time.monotonic() >= end:
                    raise TamarindError(
                        "Timed out waiting for another tamarind command that is renewing the sign-in."
                    )
                time.sleep(0.05)
            try:
                yield
            finally:
                _unlock(descriptor)
        finally:
            os.close(descriptor)

    def _read_all(self, *, strict: bool = False) -> dict[str, Any]:
        """Every profile's entry. A missing file is an empty store. A file that can't be read
        or parsed reads as empty too, except for a write (``strict``): that stops, so one
        unreadable moment never erases the other profiles' sign-ins."""
        try:
            data = json.loads(self.path.read_text())
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            if strict:
                raise TamarindError(
                    f"{self.path} can't be read, so it isn't changed. Fix or remove it, then try again."
                ) from None
            return {}
        logins = data.get("logins") if isinstance(data, dict) else None
        if isinstance(logins, dict):
            return dict(logins)
        if strict:
            # Valid JSON that is not a store: it is not overwritten, which would drop whatever
            # sign-ins it was meant to hold.
            raise TamarindError(
                f"{self.path} is not a sign-in file, so it isn't changed. Fix or remove it, then try again."
            )
        return {}

    def _make_directory(self) -> None:
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)

    def _write(self, logins: dict[str, Any]) -> None:
        self._make_directory()
        temporary = self.path.with_name(f".{CREDENTIALS_FILE}.{uuid.uuid4().hex}")
        made = False
        try:
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            handle = os.open(temporary, flags, 0o600)
            made = True
            with os.fdopen(handle, "w") as out:
                json.dump({"logins": logins}, out)
            os.replace(temporary, self.path)
        except OSError as exc:
            if made:
                try:
                    temporary.unlink()
                except OSError:
                    pass
            raise TamarindError(f"Could not save the sign-in in {self.directory}: {type(exc).__name__}") from None


def _try_lock(descriptor: int) -> bool:
    try:
        import fcntl
    except ImportError:  # Windows
        import msvcrt

        try:
            msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)  # type: ignore[attr-defined]
            return True
        except OSError:
            return False
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(descriptor: int) -> None:
    try:
        import fcntl

        fcntl.flock(descriptor, fcntl.LOCK_UN)
    except ImportError:  # Windows
        import msvcrt

        try:
            msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)  # type: ignore[attr-defined]
        except OSError:
            pass


def _entry_from_answer(token_url: str, answer: dict[str, Any], asked_at: float, before: dict[str, Any] | None) -> dict[str, Any]:
    """A profile's entry from a token answer. A renewal keeps what the answer leaves out."""
    lifetime = answer["expires_in"]
    expires_at = asked_at + lifetime
    return {
        "token_url": token_url,
        "access_token": answer["access_token"],
        "access_expires_at": expires_at,
        "access_renew_at": expires_at - min(RENEW_BEFORE, lifetime / 2),
        "refresh_token": answer.get("refresh_token") or (before or {}).get("refresh_token"),
        "refresh_expires_at": answer.get("refresh_expires_at") or (before or {}).get("refresh_expires_at"),
    }


def _read_answer(response: httpx.Response) -> dict[str, Any]:
    """A token answer's fields, checked. The answer itself is never quoted: it holds tokens."""
    try:
        body = response.json()
    except ValueError:
        body = None
    if not isinstance(body, dict) or not isinstance(body.get("access_token"), str) or not body["access_token"]:
        raise TamarindError("The token endpoint answered without an access token.")
    lifetime = body.get("expires_in")
    if isinstance(lifetime, bool) or not isinstance(lifetime, (int, float)) or not math.isfinite(lifetime) or lifetime <= 0:
        lifetime = _ASSUMED_LIFETIME
    refresh = body.get("refresh_token")
    until = body.get("refresh_expires_at")
    return {
        "access_token": body["access_token"],
        "expires_in": float(lifetime),
        "refresh_token": refresh if isinstance(refresh, str) and refresh else None,
        "refresh_expires_at": until if isinstance(until, str) and until else None,
    }


def _post_form(url: str, data: dict[str, str], timeout: float) -> httpx.Response:
    from . import __version__

    headers = {"Accept": "application/json", "User-Agent": f"tamarind-cli/{__version__}", **client_headers()}
    try:
        with httpx.Client(timeout=timeout) as client:
            # Never follow a redirect with a code or a token in the request.
            return client.post(url, data=data, headers=headers, follow_redirects=False)
    except httpx.TransportError as exc:
        from .http import detached

        # Chained without its request, which carries the code or token: the type says whether
        # it was a timeout.
        raise TamarindError(
            f"Network error talking to {url}: {type(exc).__name__}"
        ) from detached(exc)


class _SignInEnded(Exception):
    """The server refused a renewal for good (``invalid_grant``)."""


class StoredLogin:
    """A profile's browser sign-in, as a token source for requests.

    Thread-safe, and safe across processes (see the module docstring). ``token()`` and
    ``renew()`` are the calls :class:`~tamarind.oauth.ClientCredentials` has.
    """

    def __init__(
        self,
        store: LoginStore,
        profile: str,
        *,
        token_url: str,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] | None = None,
    ):
        _require_https(token_url)
        self.profile = profile
        self.token_url = token_url
        self._store = store
        self._timeout = timeout
        self._max_retries = max_retries
        self._sleep = sleep
        self._clock = clock or _now
        self._lock = threading.Lock()
        self._entry: dict[str, Any] | None = None
        self._retry_at = 0.0
        self._renewed_for_401_at: float | None = None
        self._throttled_login: object = None
        self._not_before = 0.0

    def __repr__(self) -> str:
        return f"StoredLogin(profile={self.profile!r}, token_url={self.token_url!r})"

    @property
    def flag_identity(self) -> str:
        """What the v1 flag cache keys this sign-in's answer on: a hash of the long-lived
        value, which stays the same while the one-hour tokens change."""
        entry = self._store.read(self.profile) or {}
        refresh = entry.get("refresh_token")
        digest = hashlib.sha256(refresh.encode()).hexdigest()[:24] if isinstance(refresh, str) else "none"
        return f"oauth-login\n{digest}"

    def destination_problem(self, url: str) -> str | None:
        """Why the sign-in must not be sent to ``url``, or None when it may. It goes over
        HTTPS (or to this machine) to the address it was made at, or (for a sign-in made at Tamarind's own
        site) another ``tamarind.bio`` address such as ``mcp.tamarind.bio``."""
        try:
            target = httpx.URL(url)
            made_at = httpx.URL(self.token_url)
            home = made_at.host
        except (httpx.InvalidURL, ValueError):
            return f"The browser sign-in is not sent to {url!r}: not an address."
        host = target.host
        # This machine only for a sign-in made on this machine (local development), and only
        # the very listener it was made at: another local program must not receive it.
        if host in _LOOPBACK and host == home and target.port == made_at.port and target.scheme in ("http", "https"):
            return None
        if target.scheme != "https":
            return f"The browser sign-in is only sent over HTTPS, and {host or 'that address'} is not."
        # The same host on the same port, or another address of the same Tamarind environment
        # (its app, catalog and v1 API) on the ordinary HTTPS port.
        if host == home and target.port == made_at.port:
            return None
        if target.port is None and made_at.port is None and host in environment_hosts(home):
            return None
        return (
            f"The browser sign-in is not sent to {host}: it only goes to {home} (and the other addresses "
            "of the same Tamarind environment), over HTTPS. Check TAMARIND_API_BASE, "
            "TAMARIND_CATALOG_BASE and TAMARIND_V1_API_BASE."
        )

    # -- what the commands report ------------------------------------------------------
    def snapshot(self) -> dict[str, Any]:
        """``{"ended": bool, "refreshExpiresAt": str | None}``, from the file, with no token."""
        entry = self._store.read(self.profile)
        if entry is None:
            return {"ended": False, "signedIn": False, "refreshExpiresAt": None}
        return {
            "ended": bool(entry.get("ended")),
            "signedIn": True,
            "refreshExpiresAt": entry.get("refresh_expires_at"),
        }

    # -- the calls requests make -------------------------------------------------------
    def token(self, *, budget: float | None = None) -> str:
        """The current access token: the stored one while it has more than a minute left,
        otherwise renewed (by this process, or found renewed by another one).

        ``budget`` bounds a request its caller bounds: one try within that many seconds.
        An early renewal that fails keeps the token, which still works, and is tried again
        in :data:`RETRY_EARLY_RENEWAL` seconds.
        """
        deadline = self._deadline(budget)
        with self._held(deadline):
            # The file is read every time (it is small): a sign-out or a new sign-in by
            # another command is seen at once, not an hour later.
            entry = self._reload()
            now = self._clock()
            if self._fresh(entry, now):
                return entry["access_token"]
            token = entry.get("access_token")
            usable = isinstance(token, str) and now < entry.get("access_expires_at", 0.0) - EXPIRY_SLACK
            if usable and now < self._retry_at:
                return str(token)
            try:
                # With a token that still works, one try and no sleeping: it isn't needed yet.
                entry = self._renew(deadline, patient=not usable)
            except AuthError:
                raise
            except TamarindError:
                if not usable:
                    raise
                self._retry_at = min(now + RETRY_EARLY_RENEWAL, entry["access_expires_at"] - EXPIRY_SLACK)
                return str(token)
            return entry["access_token"]

    def renew(self, rejected: str | None, *, budget: float | None = None) -> str | None:
        """A token to send again after a request sent with ``rejected`` was refused (401).

        A token another request or command has replaced it with is returned without a
        request. Otherwise one is asked for, at most once a minute; inside that minute the
        answer is None, and the 401 stands.
        """
        deadline = self._deadline(budget)
        with self._held(deadline):
            entry = self._reload()
            token = entry.get("access_token")
            if isinstance(token, str) and token != rejected:
                return token
            now = self._clock()
            # The minute belongs to the sign-in it was spent on: a replacement is not held to it.
            same = self._throttled_login == entry.get("refresh_token")
            if same and self._renewed_for_401_at is not None and now - self._renewed_for_401_at < RENEW_BEFORE:
                return None
            fresh = self._renew(deadline, patient=True, rejected=rejected)
            # Counted only once a renewal happened: a refresh that failed is tried again by
            # the next request.
            self._renewed_for_401_at = now
            self._throttled_login = fresh.get("refresh_token")
            return fresh["access_token"]

    # -- the file and the server -------------------------------------------------------
    @staticmethod
    def _fresh(entry: dict[str, Any], now: float) -> bool:
        return (
            isinstance(entry.get("access_token"), str)
            and not entry.get("ended")
            and now < entry.get("access_renew_at", 0.0)
        )

    def _reload(self) -> dict[str, Any]:
        entry = self._store.read(self.profile)
        self._entry = entry
        if entry is None:
            raise AuthError(NOT_SIGNED_IN)
        if entry.get("ended"):
            raise AuthError(ENDED_MESSAGE)
        if entry.get("token_url") != self.token_url:
            raise AuthError(_other_host_message(entry.get("token_url"), self.token_url))
        return entry

    def _deadline(self, budget: float | None) -> float | None:
        return None if budget is None else time.monotonic() + max(0.0, budget)

    @contextmanager
    def _held(self, deadline: float | None) -> Iterator[None]:
        wait = -1.0 if deadline is None else max(0.0, deadline - time.monotonic())
        if not self._lock.acquire(timeout=wait):
            raise TamarindError("Timed out waiting for an access token.")
        try:
            yield
        finally:
            self._lock.release()

    def _renew(self, deadline: float | None, *, patient: bool, rejected: str | None = None) -> dict[str, Any]:
        """Trade the long-lived value for a new token, under the file lock, unless the file
        already holds a newer one. Returns the entry that is now current."""
        wait = LOCK_WAIT if deadline is None else max(0.0, deadline - time.monotonic())
        with self._store.lock(wait):
            entry = self._reload()
            now = self._clock()
            if rejected is not None:
                if isinstance(entry.get("access_token"), str) and entry["access_token"] != rejected:
                    return entry
            elif self._fresh(entry, now):
                return entry
            refresh = entry.get("refresh_token")
            if not isinstance(refresh, str) or not refresh:
                raise AuthError(NOT_SIGNED_IN)
            try:
                answer, asked_at = self._ask(refresh, deadline, patient=patient)
            except _SignInEnded:
                self._store.put(
                    self.profile,
                    {
                        "token_url": self.token_url,
                        "ended": True,
                        "ended_at": _iso(self._clock()),
                        "refresh_expires_at": entry.get("refresh_expires_at"),
                    },
                )
                self._entry = None
                raise AuthError(ENDED_MESSAGE) from None
            fresh = _entry_from_answer(self.token_url, answer, asked_at, entry)
            try:
                self._store.put(self.profile, fresh)
            except TamarindError:
                # A new long-lived value that could not be kept is ended, not left active
                # and unknown. (An unchanged one is still what the file holds.)
                if fresh.get("refresh_token") != refresh:
                    _revoke(fresh, 5.0)
                raise
            self._entry = fresh
            return fresh

    def _ask(self, refresh: str, deadline: float | None, *, patient: bool) -> tuple[dict[str, Any], float]:
        from ._v1._transport import _backoff, _retry_after

        retries = self._max_retries if patient and deadline is None else 0
        attempt = 0
        while True:
            wait = self._not_before - time.monotonic()
            if wait > 0:
                raise _rate_limited(wait)
            timeout = self._timeout
            if deadline is not None:
                timeout = min(timeout, deadline - time.monotonic())
                if timeout <= 0:
                    raise TamarindError("Timed out waiting for an access token.")
            asked_at = self._clock()
            try:
                response = _post_form(
                    self.token_url,
                    {"grant_type": "refresh_token", "refresh_token": refresh, "client_id": CLIENT_ID},
                    timeout,
                )
            except TamarindError:
                if attempt < retries:
                    self._sleep(_backoff(attempt))
                    attempt += 1
                    continue
                raise
            if response.is_success:
                try:
                    return _read_answer(response), asked_at
                except TamarindError:
                    # A different long-lived value in a success that cannot be used is ended;
                    # the one this sign-in already holds is not touched.
                    _end_unusable(self.token_url, response, keep=refresh)
                    raise
            detail = _oauth_error(response) or {}
            status = response.status_code
            retry_after = _retry_after(response.headers.get("retry-after"))
            if status == 429 or status >= 500:
                delay = retry_after if retry_after is not None else _backoff(attempt)
                if attempt < retries and delay <= MAX_WAIT:
                    self._sleep(delay)
                    attempt += 1
                    continue
                if status == 429:
                    if retry_after is not None:
                        self._not_before = time.monotonic() + retry_after
                    raise _rate_limited(retry_after)
                raise APIError(
                    f"The token endpoint answered {status}: {detail.get('error_description') or response.reason_phrase}",
                    status_code=status,
                    detail=detail or None,
                )
            if status == 400 and detail.get("error") == "invalid_grant":
                raise _SignInEnded()
            if status == 404:
                raise AuthError(
                    f"The token endpoint at {self.token_url} answered 404: this deployment doesn't offer browser sign-in.",
                    detail=detail or None,
                )
            raise AuthError(
                f"The token endpoint refused the renewal: {detail.get('error_description') or detail.get('error') or f'HTTP {status}'}",
                detail=detail or None,
            )


def _rate_limited(wait: float | None) -> RateLimitError:
    import math

    seconds = math.ceil(wait) if wait else None
    later = f"Try again in {seconds} s." if seconds else "Try again later."
    return RateLimitError(
        f"The token endpoint is limiting requests from this client or network. {later}",
        detail={"error": "slow_down", "retryAfter": seconds},
    )


def _other_host_message(stored: object, wanted: str) -> str:
    here = httpx.URL(wanted).host
    then = httpx.URL(stored).host if isinstance(stored, str) and stored else "another address"
    return (
        f"This profile is signed in at {then}, not {here}. Its sign-in is never sent anywhere else. "
        "Run `tamarind auth login --web` for this address, or point the CLI at the one you signed in at."
    )


def environment_hosts(host: str) -> set[str]:
    """The hosts of one Tamarind environment (its app, catalog and v1 API), for a host that is
    one of them; empty for any other host. Production and staging are separate: a sign-in
    made in one is not sent to the other."""
    from ._v1.switch import _V1_FOR_HOST

    v1 = _V1_FOR_HOST.get(host.lower())
    if v1 is None:
        return set()
    return {name for name, other in _V1_FOR_HOST.items() if other == v1} | {httpx.URL(v1).host}


_SHARED: dict[tuple[str, str, str], StoredLogin] = {}
_SHARED_LOCK = threading.Lock()


def shared_login(directory: Path, profile: str, token_url: str) -> StoredLogin:
    """The one :class:`StoredLogin` this process keeps for a profile, so every client made
    in it (and every thread) shares one token."""
    key = (str(directory), profile, token_url)
    with _SHARED_LOCK:
        found = _SHARED.get(key)
        if found is None:
            found = _SHARED[key] = StoredLogin(LoginStore(directory), profile, token_url=token_url)
        return found


# -- signing in --------------------------------------------------------------------------


@dataclass(frozen=True)
class DeviceCode:
    """What the server answered to the start of a sign-in. The codes never show in a repr."""

    verification_uri: str
    user_code: str = field(repr=False)
    verification_uri_complete: str | None = field(default=None, repr=False)
    expires_in: float = DEFAULT_CODE_LIFETIME
    interval: float = DEFAULT_INTERVAL
    device_code: str = field(default="", repr=False)

    @property
    def link(self) -> str:
        """The link to show: the one with the code in it, when the server gave one."""
        return self.verification_uri_complete or self.verification_uri


@dataclass(frozen=True)
class SignedIn:
    """The result of a sign-in. No token."""

    profile: str
    refresh_expires_at: str | None
    token_url: str
    # False when an earlier sign-in this one replaced could not be ended at its server (it then
    # ends by itself at its own deadline); None when there was none.
    earlier_ended: bool | None = None


def _web_url(value: object) -> str | None:
    """A link to show a person: HTTPS, or HTTP only to this machine."""
    if not isinstance(value, str):
        return None
    parsed = urlparse(value)
    if not parsed.netloc or not parsed.hostname:
        return None
    if parsed.scheme == "https" or (parsed.scheme == "http" and parsed.hostname in _LOOPBACK):
        return value
    return None


def start_device_login(token_url: str, *, client_name: str | None = None, timeout: float = DEFAULT_TIMEOUT) -> DeviceCode:
    """Ask the server for a link and a code."""
    _require_https(token_url)
    data = {"client_id": CLIENT_ID}
    if client_name:
        data["client_name"] = client_name
    response = _post_form(sibling_url(token_url, "device_authorization"), data, timeout)
    if response.is_success:
        try:
            body = response.json()
        except ValueError:
            body = None
        body = body if isinstance(body, dict) else {}
        uri = _web_url(body.get("verification_uri"))
        complete = _web_url(body.get("verification_uri_complete"))
        device, user = body.get("device_code"), body.get("user_code")
        if not uri or not isinstance(device, str) or not device or not isinstance(user, str) or not user:
            raise TamarindError("The sign-in service answered without a link and a code. Try again shortly.")
        return DeviceCode(
            verification_uri=uri,
            user_code=user,
            verification_uri_complete=complete,
            expires_in=_positive(body.get("expires_in"), DEFAULT_CODE_LIFETIME),
            interval=_positive(body.get("interval"), DEFAULT_INTERVAL),
            device_code=device,
        )
    detail = _oauth_error(response) or {}
    status = response.status_code
    host = httpx.URL(token_url).host
    if status == 404:
        raise AuthError(
            f"Browser sign-in isn't offered at {host}. Use an API key instead: run `tamarind auth login`.",
            detail=detail or None,
        )
    if status == 503:
        raise APIError(
            "Browser sign-in is unavailable right now. Try again shortly.", status_code=503, detail=detail or None
        )
    if status == 429:
        from ._v1._transport import _retry_after

        raise _rate_limited(_retry_after(response.headers.get("retry-after")))
    text = detail.get("error_description") or detail.get("error") or f"HTTP {status}"
    if status in (401, 403):
        raise AuthError(text, detail=detail or None)
    raise APIError(f"The sign-in could not be started: {text}", status_code=status, detail=detail or None)


def _positive(value: object, default: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        return default
    return float(value)


def poll_for_approval(
    token_url: str,
    code: DeviceCode,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    sleep: Callable[[float], None] | None = None,
    monotonic: Callable[[], float] | None = None,
    on_wait: Callable[[], None] | None = None,
) -> tuple[dict[str, Any], float]:
    """Wait for the person to approve. Returns the checked token answer and the time it was asked.

    Polls every ``interval`` seconds, slower on ``slow_down``. Stops, each with one plain
    sentence, when the code is denied or expires, when its time is up and on Ctrl-C.
    The server's own sentence for a refusal is shown as it is.
    """
    from ._v1._transport import _retry_after

    sleep = sleep or _sleep
    monotonic = monotonic or _monotonic
    interval = min(MAX_INTERVAL, max(MIN_INTERVAL, code.interval))
    deadline = monotonic() + code.expires_in
    failures = 0
    expired = AuthError("The sign-in code expired before it was approved. Run `tamarind auth login --web` to try again.")
    try:
        while True:
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise expired
            sleep(min(interval, remaining))
            asked_at = time.time()
            try:
                response = _post_form(
                    token_url,
                    {"grant_type": DEVICE_GRANT, "device_code": code.device_code, "client_id": CLIENT_ID},
                    # The last try, at the code's end, is bounded by what is left of it.
                    min(timeout, max(1.0, deadline - monotonic())),
                )
            except TamarindError:
                failures += 1
                if failures >= MAX_POLL_FAILURES:
                    raise
                continue
            if response.is_success:
                try:
                    return _read_answer_with_refresh(response), asked_at
                except TamarindError:
                    # A success that cannot be used may still have issued a long-lived value:
                    # it is ended at the server rather than left active and unknown.
                    _end_unusable(token_url, response)
                    raise
            detail = _oauth_error(response) or {}
            error, text, status = detail.get("error"), detail.get("error_description"), response.status_code
            if error == "authorization_pending":
                failures = 0
                if on_wait:
                    on_wait()
                continue
            if error == "slow_down":
                failures = 0
                retry_after = _retry_after(response.headers.get("retry-after")) or 0.0
                interval = min(MAX_INTERVAL, max(interval + SLOW_DOWN_STEP, retry_after))
                continue
            if error == "expired_token":
                raise expired
            if error in ("access_denied", "invalid_grant", "invalid_client") or status in (401, 403):
                raise AuthError(text or "The sign-in was refused.", detail=detail or None)
            if status == 404:
                raise AuthError(
                    f"Browser sign-in isn't offered at {httpx.URL(token_url).host}. Use an API key instead: run `tamarind auth login`.",
                    detail=detail or None,
                )
            if status >= 500 or status == 429:
                failures += 1
                asked_wait = _retry_after(response.headers.get("retry-after"))
                if asked_wait:
                    interval = min(MAX_INTERVAL, max(interval, asked_wait))
                if failures >= MAX_POLL_FAILURES:
                    raise APIError(
                        "Browser sign-in is unavailable right now. Try again shortly.",
                        status_code=status,
                        detail=detail or None,
                    )
                continue
            raise APIError(
                f"The sign-in failed: {text or error or f'HTTP {status}'}", status_code=status, detail=detail or None
            )
    except KeyboardInterrupt:
        raise TamarindError("Sign-in cancelled. Nothing was saved.") from None


def _read_answer_with_refresh(response: httpx.Response) -> dict[str, Any]:
    answer = _read_answer(response)
    if not answer["refresh_token"]:
        raise TamarindError("The token endpoint answered without a way to renew the sign-in.")
    return answer


def _end_unusable(token_url: str, response: httpx.Response, keep: str | None = None) -> None:
    try:
        body = response.json()
    except ValueError:
        return
    refresh = body.get("refresh_token") if isinstance(body, dict) else None
    if isinstance(refresh, str) and refresh and refresh != keep:
        _revoke({"refresh_token": refresh, "token_url": token_url}, 5.0)


def sign_in(
    api_base: str,
    profile: str,
    directory: Path,
    *,
    announce: Callable[[DeviceCode], None],
    client_name: str | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    sleep: Callable[[float], None] | None = None,
    monotonic: Callable[[], float] | None = None,
    on_wait: Callable[[], None] | None = None,
) -> SignedIn:
    """Run the sign-in: start it, hand the link and code to ``announce``, wait for the
    approval and store the result in the profile's entry (replacing whatever was there).
    The caller removes a stored key or client credentials from the profile."""
    token_url = token_url_for(api_base)
    code = start_device_login(token_url, client_name=client_name, timeout=timeout)
    announce(code)
    answer, asked_at = poll_for_approval(
        token_url, code, timeout=timeout, sleep=sleep, monotonic=monotonic, on_wait=on_wait
    )
    entry = _entry_from_answer(token_url, answer, asked_at, None)
    store = LoginStore(directory)
    try:
        with store.lock():
            previous = store.read(profile)
            store.put(profile, entry)
    except TamarindError as exc:
        # Approved, but it can't be kept: end it at the server rather than leave it live
        # with nothing to end it by, and say so if even that fails.
        if _revoke(entry, 5.0) is False:
            exc.message = (
                f"{exc.message} The sign-in that was just approved could not be ended at its "
                "server either; it ends by itself at its deadline."
            )
        raise
    _forget_process_copy(directory, profile)
    # The sign-in it replaced (another address, an earlier one) is ended at its server too:
    # its long-lived value is no longer kept anywhere to end it by.
    earlier = _revoke(previous, 5.0) if previous is not None else None
    return SignedIn(
        profile=profile,
        refresh_expires_at=entry["refresh_expires_at"],
        token_url=token_url,
        earlier_ended=earlier,
    )


def _forget_process_copy(directory: Path, profile: str) -> None:
    with _SHARED_LOCK:
        for key in [k for k in _SHARED if k[0] == str(directory) and k[1] == profile]:
            del _SHARED[key]


def computer_name() -> str | None:
    try:
        return socket.gethostname()[:64] or None
    except OSError:
        return None


def _revoke(entry: dict[str, Any], timeout: float) -> bool | None:
    """Tell the server a stored sign-in is over (RFC 7009). True if it answered 200, False if
    it could not be told, None if there was nothing to tell (no long-lived value kept)."""
    refresh, url = entry.get("refresh_token"), entry.get("token_url")
    if not (isinstance(refresh, str) and refresh and isinstance(url, str) and url):
        return None
    try:
        _require_https(url)
        response = _post_form(
            sibling_url(url, "revoke"),
            {"token": refresh, "token_type_hint": "refresh_token", "client_id": CLIENT_ID},
            timeout,
        )
        return response.status_code == 200
    except TamarindError:
        return False


def custom_catalog_base(catalog_base: str, profile: str) -> str | None:
    """The catalog address to keep with the profile: one that was chosen (it is where the
    sign-in may go), or the default when the profile still holds another one from before.
    Otherwise None: the ordinary default is not pinned."""
    from .config import DEFAULT_CATALOG_BASE, _read_store

    if catalog_base.rstrip("/") != DEFAULT_CATALOG_BASE:
        return catalog_base
    kept = _read_store().get("profiles", {}).get(profile, {}).get("catalog_base")
    return catalog_base if kept else None


def keep_or_end(directory: Path, profile: str, save: Callable[[], None]) -> None:
    """Run the step that makes a new sign-in the profile's way in; if it fails, the sign-in is
    ended again (stored values gone, server told) so a failure never leaves one behind."""
    try:
        save()
    except Exception as exc:
        told = forget_login(directory, profile, timeout=3.0)
        ended = "The new sign-in was ended again." if told is not False else (
            "The new sign-in was removed here, but its server could not be told; it ends by itself."
        )
        raise AuthError(f"Could not save the profile ({exc}). {ended}") from exc


def forget_login(directory: Path, profile: str, *, timeout: float = 5.0) -> bool | None:
    """Sign the profile out: tell the server (RFC 7009), then forget the stored values.

    Returns True when the server was told, False when it could not be (the values are
    forgotten anyway), None when there was nothing to tell it (no sign-in, or one that had
    already ended). The request goes to the address the sign-in was made at.
    """
    store = LoginStore(directory)
    entry = store.read(profile)
    if entry is None:
        return None
    # Forgotten first, under the lock, then the server is told: a renewal can no longer
    # rewrite the entry, and a sign-in another command stores meanwhile is not touched.
    with store.lock():
        entry = store.read(profile)
        if entry is None:
            return None
        store.put(profile, None)
    told = _revoke(entry, timeout)
    _forget_process_copy(directory, profile)
    return told


# -- what the screen shows -----------------------------------------------------------------


def can_open_browser() -> bool:
    """A real terminal on a machine with a display: not a pipe, not over SSH."""
    if not (sys.stdout.isatty() and sys.stderr.isatty()):
        return False
    if any(os.environ.get(name) for name in ("SSH_CONNECTION", "SSH_CLIENT", "SSH_TTY")):
        return False
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    return True


def open_browser(code: DeviceCode) -> bool:
    """Open the sign-in page. It is the page without the code in it: the opener's command
    line is visible to other users of the machine, and the code never goes on one. The
    person enters the code, which is on the screen."""
    try:
        return bool(webbrowser.open(code.verification_uri, new=2))
    except Exception:  # noqa: BLE001 - a browser that won't open is not an error
        return False


def describe(code: DeviceCode, *, opening: bool = False) -> str:
    """The sign-in as a person reads it: the link, the code, one line of care, then a wait."""
    minutes = max(1, round(code.expires_in / 60))
    lines = ["Sign in to Tamarind in your browser:", "", f"  {code.link}", ""]
    if opening:
        lines += ["Opening your browser. If it asks for a code, enter:", ""]
    else:
        lines += ["Check that the page shows this code:", ""]
    lines += [
        f"  {code.user_code}",
        "",
        "Approve only if you started this sign-in yourself.",
        f"Waiting for your approval (the code works for {minutes} min). Press Ctrl-C to cancel.",
    ]
    return "\n".join(lines)


def describe_json(code: DeviceCode) -> dict[str, Any]:
    """The same for a machine: one object, on one line of stderr."""
    return {
        "event": "device_code",
        "verificationUri": code.verification_uri,
        "verificationUriComplete": code.verification_uri_complete,
        "userCode": code.user_code,
        "expiresIn": code.expires_in,
    }


def login(
    *,
    profile: str | None = None,
    api_base: str | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    show: Callable[[str], None] | None = None,
) -> SignedIn:
    """Sign in through the browser from Python (a notebook, a script): the same sign-in as
    ``tamarind auth login --web``.

    Prints the link and the code (or passes the text to ``show``), waits for the approval and
    stores the sign-in in the profile, replacing a stored key or client credentials. After it,
    ``Tamarind()`` uses it. Never opens a browser, and asks for nothing at a prompt. Raises
    :class:`~tamarind.errors.AuthError` if the sign-in is refused or the code runs out.
    """
    from .config import config_dir, load_config, save_profile

    config = load_config(profile=profile, api_base=api_base)
    out = show or (lambda text: print(text, flush=True))
    signed = sign_in(
        config.api_base,
        config.profile,
        config_dir(),
        announce=lambda code: out(describe(code)),
        client_name=computer_name(),
        timeout=timeout,
    )
    keep_or_end(
        config_dir(),
        config.profile,
        lambda: save_profile(
            config.profile,
            api_base=config.api_base,
            catalog_base=custom_catalog_base(config.catalog_base, config.profile),
            forget=("api_key", "client_id", "client_secret"),
        ),
    )
    return signed
