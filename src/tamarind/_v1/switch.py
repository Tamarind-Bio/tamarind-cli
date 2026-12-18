"""Whether a caller's requests go to the v1 API: the server says, per key.

The server answers on v1 ``GET /me`` as ``clients.useV1``, from the per-user flag
``cli-sdk-v1-api``. Anything but an explicit ``true`` means classic: a 404 (a caller
outside v1), a body that isn't JSON, the field missing or false. The answer is cached for
a few minutes per (v1 base, key); the cache never holds the key itself, only a hash of it.
For a service account's client credentials (:mod:`tamarind.oauth`) the answer is kept per
client ID, which stays the same as the hourly tokens change.

A key v1 itself refuses (its 401 problem: unknown, revoked or expired) is not "v1 is off":
the question raises that refusal as the sign-in error it is, and caches nothing. v1 and
classic read one key store, and v1 checks the key before whether the caller is in v1, so a
key that works with v1 off is answered 404 or ``useV1: false`` and never 401.

No answer at all (no connection, a timeout, a 5xx or a 429) also routes classic, for that
client, but is never cached: one failed question must not read as "v1 is off" for the next
commands. An operation only v1 has asks again, and says the v1 API couldn't be reached
(:class:`V1UnreachableError`) rather than that it isn't enabled.

The v1 base comes from the classic one, so one setting names the environment. A base
this module doesn't know (a local server) has no v1, and stays classic.
``TAMARIND_V1_API_BASE`` overrides it, for tests against another environment, and
``TAMARIND_API=classic`` turns v1 off entirely.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import uuid
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

import httpx

from tamarind.attribution import client_headers
from tamarind.errors import BROWSER_SIGN_IN_REQUIRED, TamarindError, UsageError

if TYPE_CHECKING:
    from tamarind.oauth import TokenSource

FLAG = "cli-sdk-v1-api"
PROBE_TIMEOUT = 5.0
CACHE_SECONDS = 300.0
# How long an answer is kept at all: past CACHE_SECONDS it only decides what --help
# lists (which never asks the server), until a command asks again.
KEEP_SECONDS = 7 * 24 * 3600.0
CACHE_FILE = "v1-flag.json"

_PRODUCTION = "https://api.tamarind.bio"
_STAGING = "https://api-staging.tamarind.bio"
# Hosts of the classic API and catalog, and the v1 API in the same environment.
_V1_FOR_HOST = {
    "app.tamarind.bio": _PRODUCTION,
    "mcp.tamarind.bio": _PRODUCTION,
    "staging.tamarind.bio": _STAGING,
    "mcp-staging.tamarind.bio": _STAGING,
}


# A v1 host given as the classic base: the classic base of its environment. Classic routes
# sent to the v1 host 404 (or answer in v1's shape), and no v1 base is derived from it.
_CLASSIC_FOR_V1_HOST = {
    "api.tamarind.bio": "https://app.tamarind.bio/api/",
    "api-staging.tamarind.bio": "https://staging.tamarind.bio/api/",
}


class V1NotEnabledError(UsageError):
    """An operation only the v1 API has, for a caller it isn't enabled for yet."""

    def __init__(self, what: str):
        super().__init__(f"{what} uses the v1 API, which isn't enabled for this account yet.")


class V1UnreachableError(TamarindError):
    """An operation only the v1 API has, when v1 ``GET /me`` got no answer (no connection, a
    timeout, a 5xx or a 429), so whether v1 is on for the caller is unknown. Nothing was sent."""

    def __init__(self, what: str, v1_base: str | None):
        # Only the host: a base given with credentials in it (``user:pass@``) mustn't reach a log.
        try:
            host = httpx.URL(v1_base).host if v1_base else ""
        except (httpx.InvalidURL, TypeError, ValueError):
            host = ""
        super().__init__(
            f"{what} uses the v1 API, and {host or 'the v1 API'} didn't answer whether it's "
            "enabled for this account. Nothing was sent; try again."
        )


def v1_base_for(base_url: str | None) -> str | None:
    """The v1 base for a classic API or catalog base; None when there isn't one."""
    override = os.environ.get("TAMARIND_V1_API_BASE", "").strip()
    if override:
        return override.rstrip("/")
    try:
        host = httpx.URL(str(base_url or "")).host
    except (httpx.InvalidURL, TypeError, ValueError):
        return None
    return _V1_FOR_HOST.get(host)


def classic_base_for(base_url: str) -> str:
    """The classic base to use for `base_url`: the environment's classic base when it names a
    v1 host (``https://api-staging.tamarind.bio``), else `base_url` unchanged."""
    try:
        url = httpx.URL(base_url)
    except (httpx.InvalidURL, TypeError, ValueError):
        return base_url
    classic = _CLASSIC_FOR_V1_HOST.get(url.host)
    if classic is None or url.path.strip("/"):
        return base_url
    return classic


def disabled() -> bool:
    """``TAMARIND_API=classic``: never ask, never route."""
    return os.environ.get("TAMARIND_API", "").strip().lower() == "classic"


def cache_key(v1_base: str, api_key: str) -> str:
    return hashlib.sha256(f"{v1_base}\n{api_key}".encode()).hexdigest()


class FlagCache(Protocol):
    def get(self, key: str, *, max_age: float = CACHE_SECONDS) -> bool | None: ...

    def set(self, key: str, value: bool) -> None: ...


class MemoryFlagCache:
    """Answers kept in this process."""

    def __init__(self) -> None:
        self._items: dict[str, tuple[bool, float]] = {}
        self._lock = threading.Lock()

    def get(self, key: str, *, max_age: float = CACHE_SECONDS) -> bool | None:
        with self._lock:
            item = self._items.get(key)
        if item is None or time.monotonic() - item[1] > max_age:
            return None
        return item[0]

    def set(self, key: str, value: bool) -> None:
        with self._lock:
            self._items[key] = (value, time.monotonic())


class FileFlagCache:
    """Answers kept in ``<directory>/v1-flag.json`` (mode 0600), so separate processes
    (CLI commands) share them. Best effort: a file that can't be read or written just
    means asking again."""

    def __init__(self, directory: str | os.PathLike[str]):
        self.path = Path(directory) / CACHE_FILE

    def _read(self) -> dict[str, dict[str, object]]:
        try:
            data = json.loads(self.path.read_text())
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    @staticmethod
    def _fresh(entry: object, now: float, max_age: float) -> bool:
        if not isinstance(entry, dict):
            return False
        at = entry.get("at")
        return isinstance(at, (int, float)) and 0 <= now - at <= max_age

    def get(self, key: str, *, max_age: float = CACHE_SECONDS) -> bool | None:
        entry = self._read().get(key)
        if not isinstance(entry, dict) or not self._fresh(entry, time.time(), max_age):
            return None
        value = entry.get("useV1")
        return value if isinstance(value, bool) else None

    def set(self, key: str, value: bool) -> None:
        now = time.time()
        data = {k: v for k, v in self._read().items() if self._fresh(v, now, KEEP_SECONDS)}
        data[key] = {"useV1": value, "at": now}
        # A fresh, unguessable name, opened only if nothing is there yet and never through
        # a link: in a shared config directory nobody can plant a file or symlink for the
        # write to land on.
        temporary = self.path.with_name(f".{CACHE_FILE}.{uuid.uuid4().hex}")
        made = False
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            handle = os.open(temporary, flags, 0o600)
            made = True
            with os.fdopen(handle, "w") as out:
                json.dump(data, out)
            os.replace(temporary, self.path)
        except OSError:
            if made:  # only ever remove the file this write made
                try:
                    temporary.unlink()
                except OSError:
                    pass


_PROCESS_CACHE = MemoryFlagCache()


def probe(
    v1_base: str,
    api_key: str | TokenSource,
    *,
    timeout: float = PROBE_TIMEOUT,
    budget: float | None = None,
) -> bool | None:
    """Ask v1 ``GET /me`` once (no retries): True only for ``clients.useV1: true``, False for
    any other answer, None for no answer (no connection, a timeout, a 5xx or a 429). A
    credential v1 refuses raises that refusal (:func:`_raise_if_refused`).

    ``api_key`` may be a service account's client credentials: the question is asked with
    their token, renewed once if it is refused with 401. A token that can't be had raises
    the token endpoint's error, as the request after this question would. ``budget``, the
    deadline of the request that needs the answer, bounds getting the token
    (:meth:`~tamarind.oauth.ClientCredentials.token`).
    """
    from tamarind import __version__

    credentials = None if isinstance(api_key, str) else api_key
    headers = {
        "Accept": "application/json",
        "User-Agent": f"tamarind-cli/{__version__}",
        **client_headers(),
    }
    token = api_key if isinstance(api_key, str) else api_key.token(budget=budget)
    try:
        with httpx.Client(timeout=timeout) as client:

            def ask(key: str) -> httpx.Response:
                return client.get(
                    f"{v1_base}/me", headers={**headers, "x-api-key": key}, follow_redirects=False
                )

            response = ask(token)
            if response.status_code == 401 and credentials is not None:
                renewed = credentials.renew(token, budget=budget)
                if renewed is not None:
                    response = ask(renewed)
        if response.status_code in (401, 403):
            _raise_if_refused(response)
        if response.status_code == 429 or response.status_code >= 500:
            return None
        if response.status_code != 200:
            return False
        body = response.json()
    except httpx.HTTPError:
        return None
    except ValueError:
        return False
    clients = body.get("clients") if isinstance(body, dict) else None
    return isinstance(clients, dict) and clients.get("useV1") is True


def _raise_if_refused(response: httpx.Response) -> None:
    """v1's own word that the credential is refused is the answer, not "v1 is off": its 401
    problem (the key is unknown, revoked or expired), or its 403 saying the organization
    requires the browser sign-in. Raised as the sign-in error classic raises (exit code 3),
    with v1's problem document. A 401 or 403 that isn't v1's problem document (a proxy in
    between answered) says nothing about the key, and is left to mean classic."""
    from .classic import classic_error
    from .errors import ProblemError

    try:
        body = response.json()
    except ValueError:
        return
    code = body.get("code") if isinstance(body, dict) else None
    if not isinstance(code, str):
        return
    if response.status_code == 401 or code == BROWSER_SIGN_IN_REQUIRED:
        raise classic_error(ProblemError.from_response(response))


class Switch:
    """One client's answer to "does this key use v1?", asked when first needed and then
    kept for the client's life, so a long wait never changes API halfway through. A new
    client reads the shared cache, so a changed flag reaches the next command (or client)
    within :data:`CACHE_SECONDS`."""

    def __init__(
        self,
        api_key: str | None,
        v1_base: str | None,
        cache: FlagCache | None = None,
        *,
        credentials: TokenSource | None = None,
    ):
        self.api_key = api_key
        self.credentials = credentials
        self.v1_base = v1_base.rstrip("/") if v1_base else None
        self._cache = cache
        self._lock = threading.Lock()
        self._known: bool | None = None
        # The kept answer is classic only because the question got no answer.
        self._unanswered = False
        # A later answer, asked for an operation only v1 has (see ``answered``).
        self._later: bool | None = None

    def _ask(self, key: str, budget: float | None) -> bool | None:
        """Ask the server; an answer (never a non-answer) goes to the caches."""
        assert self.v1_base is not None
        asked_with = self.credentials if self.credentials is not None else self.api_key
        assert asked_with is not None
        known = probe(self.v1_base, asked_with, budget=budget)
        if known is not None:
            for cache in self._caches():
                cache.set(key, known)
        return known

    def _key(self) -> str | None:
        identity = self.credentials.flag_identity if self.credentials is not None else self.api_key
        if not identity or not self.v1_base or disabled():
            return None
        return cache_key(self.v1_base, identity)

    def _caches(self) -> list[FlagCache]:
        # This process's answers first, then the given cache (the CLI's file): a cache
        # file that can't be written still means one question per process, not per client.
        caches: list[FlagCache] = [_PROCESS_CACHE]
        if self._cache is not None and self._cache is not _PROCESS_CACHE:
            caches.append(self._cache)
        return caches

    def _read(self, key: str, max_age: float) -> bool | None:
        for cache in self._caches():
            value = cache.get(key, max_age=max_age)
            if value is not None:
                return value
        return None

    def cached(self, *, max_age: float = CACHE_SECONDS) -> bool | None:
        """This client's answer, or else one no older than ``max_age`` in the caches;
        never the network."""
        key = self._key()
        if key is None:
            return False
        if self._known is not None:
            return self._known
        return self._read(key, max_age)

    def last_known(self) -> bool | None:
        """The last answer kept (``--help`` lists v1 commands by it), however old."""
        return self.cached(max_age=KEEP_SECONDS)

    def on(self, *, budget: float | None = None) -> bool:
        """Whether this key uses v1, asking the server once if no cache knows. ``budget``
        is the deadline of the request that needs the answer (see :func:`probe`)."""
        key = self._key()
        if key is None:
            return False
        with self._lock:
            if self._known is not None:
                return self._known
            known = self._read(key, CACHE_SECONDS)
            if known is None:
                known = self._ask(key, budget)
                if known is None:
                    # No answer: classic, as before, but uncached (``_ask``), so the next
                    # client or command asks again.
                    self._unanswered, known = True, False
            # Kept for this client's life, however it was learned: a long wait never
            # changes API halfway through.
            self._known = known
            return known

    def answered(self, *, budget: float | None = None) -> bool | None:
        """For an operation only v1 has: whether this key uses v1, or None when the server
        still gives no answer. Such an operation routes nowhere, so asking again can't
        change API under anything: when this client's kept answer is classic only for want
        of an answer, it asks again, each time, until an answer comes; that one is kept.
        A request it lets through goes to v1 whatever :meth:`on` says (a classic-shaped
        request with parameters only v1 has: ``HTTPClient._serve``'s ``v1_only``)."""
        if self.on(budget=budget):
            return True
        if not self._unanswered:
            return False
        key = self._key()
        if key is None:
            return False
        with self._lock:
            if self._later is None:
                self._later = self._ask(key, budget)
            return self._later
