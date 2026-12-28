"""Send v1 requests built by the generated client: auth, retries, idempotency, errors.

The generated endpoint modules own the wire shape (method, path, query and header
names, body). This module adds what every call shares: the ``x-api-key`` header (an
API key, or a service account's access token from :mod:`tamarind.oauth`, renewed once
when a call is refused with 401), an ``Idempotency-Key`` on the operations that take one,
retries with backoff on 429 and 5xx that honor ``Retry-After``, and
:class:`ProblemError` for every failure.
"""

from __future__ import annotations

import datetime
import email.utils
import enum
import random
import time
import types
import typing
import uuid
from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Any

import httpx
from dateutil.parser import isoparse

from tamarind import client_version
from tamarind.attribution import client_headers
from tamarind.errors import TamarindError
from tamarind.http import detached
from tamarind._v1._contract import COMMA_JOINED_QUERY
from tamarind._v1._generated.types import UNSET, Unset
from tamarind._v1.errors import ProblemError, as_classic

if TYPE_CHECKING:
    from tamarind.oauth import TokenSource

DEFAULT_BASE_URL = "https://api.tamarind.bio"
DEFAULT_TIMEOUT = 60.0
DEFAULT_MAX_RETRIES = 3
# Waits longer than this are not slept through; the error is raised instead.
MAX_RETRY_AFTER = 120.0
# Repeating these can't change anything. A DELETE is not here: after a lost answer a
# repeat could delete a file or tool someone just made at the freed path or name.
_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
_LOOPBACK = {"localhost", "127.0.0.1", "::1"}


class Transport:
    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str,
        timeout: float,
        max_retries: int,
        version: str | None,
        http_client: httpx.Client | None = None,
        sleep: Callable[[float], None] = time.sleep,
        credentials: TokenSource | None = None,
    ):
        headers = {
            "Accept": "application/json",
            "User-Agent": f"tamarind-cli/{_version()}",
            **client_headers(),
        }
        if api_key:
            headers["x-api-key"] = api_key
        from tamarind.oauth import require_destination

        require_destination(credentials, base_url)
        self._credentials = credentials
        self._timeout = timeout
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        self.version = version
        self._sleep = sleep
        self._client = http_client or httpx.Client(timeout=timeout)
        self._owns_client = http_client is None
        self._headers = headers
        # Signed storage URLs must never see the API key.
        # A caller's client carries their network settings (proxy, trust store), so signed
        # uploads go through its transports, but never its headers, cookies or params
        # (see _send_unlogged).
        self._storage = http_client or httpx.Client(timeout=timeout)

    def close(self) -> None:
        if self._owns_client:
            self._client.close()
            self._storage.close()

    # -- API calls --------------------------------------------------------
    def call(
        self,
        endpoint: types.ModuleType,
        body: Any = UNSET,
        extra_headers: Mapping[str, str] | None = None,
        repeat_safe: bool = False,
        signed_redirect: bool = False,
        **arguments: Any,
    ) -> httpx.Response:
        """Build one request with ``endpoint._get_kwargs`` and send it.

        ``repeat_safe`` marks a request the contract says can be repeated (it is also
        implied by GET and by an operation that takes an ``Idempotency-Key``). A failure raised after retries
        carries ``idempotency_key``, so a caller can repeat the same intent safely.

        ``signed_redirect`` is for an answer that may be a redirect to a signed storage link
        (a benchmark's results CSV too big to send inline). The API hands that link only to a
        caller whose key comes as ``Authorization: Bearer``, which clients drop across a
        redirect, unlike ``x-api-key``. So this one request sends the key (or token) that way,
        and the link is then fetched here with no credentials at all.
        """
        build = endpoint._get_kwargs
        hints = _hints(build)
        unknown = set(arguments) - set(hints) - {"return", "body"}
        if unknown:
            raise TypeError(f"unexpected argument(s): {', '.join(sorted(unknown))}")
        values = {
            name: _coerce(hints.get(name), value)
            for name, value in arguments.items()
            if value is not None
        }
        if "idempotency_key" in hints and "idempotency_key" not in values:
            values["idempotency_key"] = str(uuid.uuid4())
        if self.version is not None:
            values.setdefault("tamarind_version", self.version)
        json_body = _json_body(body)
        if "body" in hints and json_body is not UNSET:
            values["body"] = _Body(json_body)
        elif json_body is not UNSET:
            raise TypeError(f"{endpoint.__name__.rsplit('.', 1)[-1]} takes no request body")
        request = build(**values)
        if json_body is not UNSET:
            request["json"] = json_body
        elif isinstance(request.get("json"), Unset):
            # A body the contract lets be null as well as left out: the generated builder
            # puts its UNSET default in as the JSON. Left out means no body.
            del request["json"]
        params = request.get("params")
        for name in COMMA_JOINED_QUERY.get(endpoint.__name__.rsplit(".", 1)[-1], ()):
            if params and isinstance(params.get(name), list):
                params[name] = ",".join(str(item) for item in params[name])
        headers = httpx.Headers(request.get("headers") or {})
        headers.update(extra_headers or {})
        # Repeatable when the contract says so: an operation that takes an Idempotency-Key
        # (a header added through extra_headers doesn't count), or one marked repeat-safe.
        repeat_safe = repeat_safe or "idempotency_key" in hints
        try:
            response = self.send(
                request["method"].upper(),
                self.base_url + request["url"],
                params=request.get("params"),
                headers=headers,
                json=request.get("json"),
                repeat_safe=repeat_safe,
                bearer=signed_redirect,
            )
            if signed_redirect and response.is_redirect:
                return self.get_signed(str(response.url.join(response.headers["location"])))
            return response
        except TamarindError as error:
            # The key on the wire, so an inconclusive submit can be repeated without duplicating it.
            error.idempotency_key = headers.get("idempotency-key")  # type: ignore[attr-defined]
            raise

    def send(
        self,
        method: str,
        url: str,
        *,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | httpx.Headers | None = None,
        json: Any = None,
        repeat_safe: bool = False,
        bearer: bool = False,
    ) -> httpx.Response:
        """Send one API request. ``bearer`` sends the key or token as
        ``Authorization: Bearer`` instead of ``x-api-key``, and returns a redirect that names
        a ``Location`` as the answer, for the caller to follow without credentials."""
        merged = httpx.Headers(self._headers)
        merged.update(headers or {})
        repeat_safe = repeat_safe or method in _SAFE_METHODS
        credentials = self._credentials
        # A client made for one try (a wait's bounded request: no retries, the remaining
        # deadline as its timeout) gets its token within that timeout too.
        budget = self._timeout if self.max_retries == 0 else None
        renewed = False

        def request(token: str | None) -> httpx.Response:
            sent = httpx.Headers(merged)
            if token is not None:
                sent["x-api-key"] = token
            if bearer:
                key = sent.pop("x-api-key", None)
                if key:
                    sent["Authorization"] = f"Bearer {key}"
            # Never follow a redirect with the key, even on a caller's client that would.
            return self._client.request(
                method, url, params=params, headers=sent, json=json, follow_redirects=False
            )

        def attempt() -> httpx.Response:
            nonlocal renewed
            token = credentials.token(budget=budget) if credentials is not None else None
            response = request(token)
            # A 401 is refused before any work, so sending again is safe; once per call.
            if response.status_code == 401 and credentials is not None and not renewed:
                renewed = True
                fresh = credentials.renew(token, budget=budget)
                if fresh is not None:
                    response = request(fresh)
            return response

        return self._with_retries(
            attempt, repeat_safe=repeat_safe, api=True, redirect_answers=bearer
        )

    # -- storage (signed URLs) --------------------------------------------
    def require_secure(self, url: object) -> None:
        """Signed query strings are credentials: never send them, or a file, in the clear,
        unless the API itself is a plain-HTTP server on this machine (local development)."""
        secure = isinstance(url, str) and url.startswith("https://")
        local = isinstance(url, str) and httpx.URL(self.base_url).host in _LOOPBACK
        if not (secure or local):
            raise TamarindError("The upload session named a storage URL that isn't HTTPS.")

    def get_signed(self, url: str) -> httpx.Response:
        """GET a signed storage URL, without the API key or any header of a caller's client."""
        self.require_secure(url)
        return self._with_retries(
            lambda: self._send_unlogged("GET", url, None, {}), repeat_safe=True, api=False
        )

    def put_signed(self, url: str, content: Any, headers: Mapping[str, str]) -> httpx.Response:
        """PUT bytes to a signed storage URL, without the API key."""
        self.require_secure(url)
        return self._with_retries(
            lambda: self._send_unlogged("PUT", url, content(), headers),
            repeat_safe=True,
            api=False,
        )

    def _send_unlogged(
        self, method: str, url: str, content: Any, headers: Mapping[str, str]
    ) -> httpx.Response:
        """Send a request below ``httpx.Client``, whose INFO log line would carry the signed URL
        (a credential) into the application's logs. The transport is the one the client
        picks for this URL, so ``HTTPS_PROXY``/``NO_PROXY`` routing and a caller's proxy and
        trust settings still apply. The request itself is built fresh, not with
        ``build_request``: a caller's client would add its default headers, cookies and
        query params, sending their credentials to the storage host (and its params would
        replace the URL's signature)."""
        request = httpx.Request(
            method,
            url,
            content=content,
            headers=dict(headers),
            extensions={"timeout": self._storage.timeout.as_dict()},
        )
        response = self._storage._transport_for_url(request.url).handle_request(request)
        try:
            response.read()
        finally:
            response.close()
        response.request = request
        return response

    # -- retries ----------------------------------------------------------
    def _with_retries(
        self,
        send: Callable[[], httpx.Response],
        *,
        repeat_safe: bool,
        api: bool,
        redirect_answers: bool = False,
    ) -> httpx.Response:
        attempt = 0
        while True:
            try:
                response = send()
            except httpx.TransportError as exc:
                # A connection that never opened sent nothing, so any request may retry it.
                never_sent = isinstance(
                    exc, (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
                )
                if attempt < self.max_retries and (repeat_safe or never_sent):
                    self._sleep(_backoff(attempt))
                    attempt += 1
                    continue
                raise TamarindError(f"Network error: {exc}") from detached(exc)
            if api:
                client_version.record(response)
            if response.is_success or (
                redirect_answers and response.is_redirect and "location" in response.headers
            ):
                return response
            error = ProblemError.from_response(response) if api else _storage_error(response)
            delay = _retry_delay(response, error, repeat_safe=repeat_safe, attempt=attempt)
            if delay is None or attempt >= self.max_retries:
                # Also the classic class for its status: one mapping for every operation.
                raise client_version.with_upgrade_hint(as_classic(error), response)
            self._sleep(delay)
            attempt += 1


def decode(response: httpx.Response) -> Any:
    """The answer as JSON, ``None`` for an empty answer, or the raw bytes."""
    if response.status_code == 204 or not response.content:
        return None
    media = response.headers.get("content-type", "").split(";")[0].strip().lower()
    if media == "application/json" or media.endswith("+json"):
        return response.json()
    return response.content


class _Body:
    """Hands a plain JSON body to a generated ``_get_kwargs`` (which calls ``to_dict``)."""

    def __init__(self, value: Any):
        self._value = value

    def to_dict(self) -> Any:
        return self._value


def _json_body(body: Any) -> Any:
    if body is UNSET or body is None:
        return UNSET
    to_dict = getattr(body, "to_dict", None)
    return to_dict() if callable(to_dict) else body


def _retry_delay(
    response: httpx.Response, error: ProblemError, *, repeat_safe: bool, attempt: int
) -> float | None:
    if error.retryable is False or response.headers.get("idempotent-replayed") == "true":
        return None
    status = response.status_code
    retry_after = _retry_after(response.headers.get("retry-after"))
    if status == 429 or status == 503 or (status == 409 and retry_after is not None):
        # Refused before any work, or the server asked us to come back.
        pass
    elif error.retryable is True:
        # The server says a repeat can help (e.g. 400 write_contended: nothing was stored).
        pass
    elif status >= 500 and repeat_safe:
        pass
    else:
        return None
    if retry_after is not None:
        return retry_after if retry_after <= MAX_RETRY_AFTER else None
    return _backoff(attempt)


def _retry_after(value: str | None) -> float | None:
    if not value:
        return None
    value = value.strip()
    try:
        seconds = float(value)
    except ValueError:
        seconds = None
    if seconds is not None:
        # "Infinity" and "NaN" parse as numbers but are no wait anyone can honor.
        return max(0.0, seconds) if seconds == seconds and abs(seconds) != float("inf") else None
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return max(0.0, (when - datetime.datetime.now(datetime.timezone.utc)).total_seconds())


def _backoff(attempt: int) -> float:
    return min(8.0, 0.5 * 2**attempt) * (0.5 + random.random() / 2)


def _storage_error(response: httpx.Response) -> ProblemError:
    return ProblemError(
        status=response.status_code,
        code="storage_error",
        title=response.reason_phrase,
        detail=f"signed URL answered {response.status_code}: {response.text.strip()[:300]}",
        headers=response.headers,
    )


_HINTS: dict[Callable[..., Any], dict[str, Any]] = {}


def _hints(function: Callable[..., Any]) -> dict[str, Any]:
    if function not in _HINTS:
        _HINTS[function] = typing.get_type_hints(function)
    return _HINTS[function]


def _coerce(hint: Any, value: Any) -> Any:
    """Turn plain strings into the enums and datetimes a generated signature expects."""
    members = [m for m in _members(hint) if m is not Unset and m is not type(None)]
    if any(typing.get_origin(m) is list for m in members) and not isinstance(value, list):
        value = [value]
    if isinstance(value, list):
        inner = [a for m in members if typing.get_origin(m) is list for a in typing.get_args(m)]
        return [_coerce_scalar(inner, item) for item in value] if inner else value
    return _coerce_scalar(members, value)


def _coerce_scalar(members: list[Any], value: Any) -> Any:
    if isinstance(value, str):
        for member in members:
            if isinstance(member, type) and issubclass(member, enum.Enum):
                try:
                    return member(value)
                except ValueError:
                    allowed = ", ".join(str(item.value) for item in member)
                    raise ValueError(f"{value!r} is not one of: {allowed}") from None
            if member is datetime.datetime:
                return isoparse(value)
            if member is datetime.date:
                return datetime.date.fromisoformat(value)
    return value


def _members(hint: Any) -> list[Any]:
    if hint is None:
        return []
    origin = typing.get_origin(hint)
    if origin is typing.Union or origin is types.UnionType:
        return [m for arg in typing.get_args(hint) for m in _members(arg)]
    return [hint]


def _version() -> str:
    from tamarind import __version__

    return __version__


__all__ = ["DEFAULT_BASE_URL", "Transport", "decode", "UNSET"]
