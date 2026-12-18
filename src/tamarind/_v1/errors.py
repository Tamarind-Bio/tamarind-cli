"""The one exception type the v1 SDK raises for an API error, and the classic class each is too."""

from __future__ import annotations

from typing import Any

import httpx

from tamarind.errors import (
    BROWSER_SIGN_IN_REQUIRED,
    APIError,
    AuthError,
    BrowserSignInRequired,
    BudgetError,
    ExitCode,
    NotFoundError,
    RateLimitError,
    TamarindError,
    ValidationError,
)

_AUTH_CODES = {"authentication_required", "invalid_api_key", "agent_trial_expired", BROWSER_SIGN_IN_REQUIRED}
_BUDGET_CODES = {"budget_exceeded", "quota_exceeded"}


class ProblemError(TamarindError):
    """An API answer that is not a success, carrying its RFC 9457 problem document.

    ``code`` is the stable, machine-readable reason: switch on it, not on ``title``.
    ``errors`` lists every field-level problem (``pointer``, ``detail``, ``suggestion``...).
    ``problem`` is the whole document, including any extension member such as
    ``existingId`` or ``currentVersion``.
    """

    def __init__(
        self,
        *,
        status: int,
        code: str,
        type: str = "about:blank",
        title: str = "",
        detail: str | None = None,
        errors: list[dict[str, Any]] | None = None,
        retryable: bool | None = None,
        request_id: str | None = None,
        problem: dict[str, Any] | None = None,
        headers: httpx.Headers | None = None,
    ):
        self.status = status
        self.code = code
        self.type = type
        self.title = title
        self.detail = detail
        self.errors = list(errors or [])
        self.retryable = retryable
        self.request_id = request_id
        self.problem = dict(problem or {})
        self.headers = headers if headers is not None else httpx.Headers()
        # TamarindError keeps ``detail`` too: here it is the problem's own ``detail``.
        super().__init__(self._message(), detail=detail)
        self.exit_code = _exit_code(status, code)

    @classmethod
    def from_response(cls, response: httpx.Response) -> "ProblemError":
        body: Any
        try:
            body = response.json()
        except ValueError:
            body = None
        status = response.status_code
        if isinstance(body, dict) and isinstance(body.get("code"), str):
            errors = body.get("errors")
            made = BrowserSignInProblem if body["code"] == BROWSER_SIGN_IN_REQUIRED else cls
            return made(
                status=int(body.get("status") or status),
                code=body["code"],
                type=str(body.get("type") or "about:blank"),
                title=str(body.get("title") or ""),
                detail=body.get("detail") if isinstance(body.get("detail"), str) else None,
                errors=[item for item in errors if isinstance(item, dict)]
                if isinstance(errors, list)
                else None,
                retryable=body.get("retryable")
                if isinstance(body.get("retryable"), bool)
                else None,
                request_id=body.get("requestId") or response.headers.get("x-request-id"),
                problem=body,
                headers=response.headers,
            )
        # Not a problem document (a gateway or proxy answered): keep what there is.
        if isinstance(body, dict):
            text = str(body.get("message") or body.get("detail") or body.get("error") or "")
        else:
            text = response.text.strip()[:500]
        return cls(
            status=status,
            code=_status_code_name(status),
            title=response.reason_phrase,
            detail=text or None,
            request_id=response.headers.get("x-request-id"),
            problem=body if isinstance(body, dict) else None,
            headers=response.headers,
        )

    def _message(self) -> str:
        message = f"{self.status} {self.code}"
        if self.detail:
            message += f": {self.detail}"
        for item in self.errors[:5]:
            pointer = item.get("pointer") or ""
            text = item.get("detail") or item.get("code") or ""
            suggestion = item.get("suggestion")
            message += f"\n  {pointer} {text}".rstrip()
            if suggestion:
                message += f" (did you mean {suggestion!r}?)"
        if len(self.errors) > 5:
            message += f"\n  ... and {len(self.errors) - 5} more"
        return message


class BrowserSignInProblem(ProblemError, BrowserSignInRequired):
    """v1's answer to a person's key when their organization requires browser sign-in: the
    problem document, and the same exception the classic API's answer becomes. Its message
    is the server's sentence."""

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        if self.detail:
            self.args = (self.detail,)


class AuthProblem(ProblemError, AuthError):
    """v1 refused the key or its access (401, or an auth code)."""


class NotFoundProblem(ProblemError, NotFoundError):
    """v1 answered 404."""


class ValidationProblem(ProblemError, ValidationError):
    """v1 answered 400 or 422."""


class RateLimitProblem(ProblemError, RateLimitError):
    """v1 answered 429."""


class BudgetProblem(ProblemError, BudgetError):
    """v1 refused for budget or quota."""


class APIProblem(ProblemError, APIError):
    """Any other v1 refusal; ``status_code`` is its status, as classic's APIError has."""


def _classic_class(error: ProblemError) -> type[ProblemError]:
    if error.code in _BUDGET_CODES:
        return BudgetProblem
    if error.status == 401 or error.code in _AUTH_CODES:
        return AuthProblem
    if error.status == 404:
        return NotFoundProblem
    if error.status in (400, 422):
        return ValidationProblem
    if error.status == 429:
        return RateLimitProblem
    return APIProblem


def as_classic(error: ProblemError) -> ProblemError:
    """The same error, made the classic class for its status or code as well (``AuthError``,
    ``NotFoundError``, ``ValidationError``, ``RateLimitError``, ``BudgetError``, or ``APIError``
    with ``status_code``). The one mapping, for every v1 answer the client raises, whether the
    request was one of today's or an operation only v1 has: so ``except NotFoundError``
    catches a 404 from either, and it is still a ``ProblemError`` with v1's problem document
    and exit code."""
    if not isinstance(error, (AuthError, NotFoundError, ValidationError, RateLimitError, BudgetError, APIError)):
        error.__class__ = _classic_class(error)
        if isinstance(error, APIError):
            error.status_code = error.status
    return error


def _exit_code(status: int, code: str) -> int:
    if status == 401 or code in _AUTH_CODES:
        return ExitCode.AUTH
    if code in _BUDGET_CODES:
        return ExitCode.BUDGET
    if status == 404:
        return ExitCode.NOT_FOUND
    if status in (400, 422):
        return ExitCode.VALIDATION
    if status == 429:
        return ExitCode.RATE_LIMIT
    return ExitCode.ERROR


def _status_code_name(status: int) -> str:
    names = {
        400: "bad_request",
        401: "authentication_required",
        403: "forbidden",
        404: "not_found",
        409: "conflict",
        413: "payload_too_large",
        422: "unprocessable_content",
        429: "rate_limited",
        502: "bad_gateway",
        503: "service_unavailable",
        504: "gateway_timeout",
    }
    return names.get(status, "internal_error" if status >= 500 else f"http_{status}")
