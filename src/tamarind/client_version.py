"""The oldest tamarind-cli a server still answers in a shape this client can read.

The server names it on its responses as ``X-Tamarind-Min-Cli-Version``. A response that
doesn't match the generated contract is most often an outdated CLI, so that error says
which version the server needs and which one is installed (:func:`contract_mismatch`).
The header is remembered per process: the error is raised after the response that carried
it has been parsed, sometimes several calls later.
"""

from __future__ import annotations

import re
import threading
from typing import Any

from .errors import TamarindError

HEADER = "X-Tamarind-Min-Cli-Version"
UPGRADE = "pip install -U tamarind-cli"

_VERSION = re.compile(r"^\d+(?:\.\d+){0,3}$")
_lock = threading.Lock()
_minimum: str | None = None


def installed() -> str:
    from . import __version__

    return __version__


def record(response: Any) -> None:
    """Remember the server's minimum client version from ``response`` (any response with
    ``headers``); a missing or malformed value leaves the last one in place."""
    global _minimum
    headers = getattr(response, "headers", None)
    if headers is None:
        return
    try:
        value = headers.get(HEADER)
    except (AttributeError, TypeError):
        return
    if not isinstance(value, str):
        return
    value = value.strip().lstrip("vV")
    if not _VERSION.match(value):
        return
    with _lock:
        _minimum = value


def minimum() -> str | None:
    """The last minimum version a server named in this process, if any."""
    with _lock:
        return _minimum


def reset() -> None:
    """Forget the recorded minimum (tests)."""
    global _minimum
    with _lock:
        _minimum = None


def _parts(version: str) -> tuple[int, ...] | None:
    match = re.match(r"^\s*v?(\d+(?:\.\d+){0,3})", version)
    if not match:
        return None
    parts = [int(part) for part in match.group(1).split(".")]
    return tuple(parts + [0] * (4 - len(parts)))


def is_older(version: str, than: str) -> bool | None:
    """Whether ``version`` sorts before ``than``; None when either isn't a version."""
    mine, theirs = _parts(version), _parts(than)
    if mine is None or theirs is None:
        return None
    return mine < theirs


def hint(response: Any = None) -> str:
    """The sentence a contract mismatch appends: the version the server needs when it said,
    else that an outdated CLI is the usual cause. Always names the installed version."""
    if response is not None:
        record(response)
    have = installed()
    need = minimum()
    if need is None:
        return (
            f"This usually means tamarind-cli {have} is older than the server; "
            f"upgrade with `{UPGRADE}`."
        )
    if is_older(have, need) is False:
        return (
            f"This server needs tamarind-cli >= {need} and you have {have}, so this is "
            "not a version mismatch; please report it to support@tamarind.bio."
        )
    return f"This server needs tamarind-cli >= {need} (you have {have}); upgrade with `{UPGRADE}`."


def with_upgrade_hint(error: TamarindError) -> TamarindError:
    """``error`` with the upgrade sentence added when the server named a minimum client
    version newer than this one, so a request an outdated CLI sent that the server refused
    says why."""
    need = minimum()
    if need is not None and is_older(installed(), need):
        error.message = f"{error.message} {hint()}"
    return error


def contract_mismatch(product: str, response: Any = None) -> TamarindError:
    """The error for a ``product`` response ("Custom Tools", "Pipelines") that didn't match
    the generated contract, with the upgrade hint."""
    return TamarindError(f"{product} response did not match the generated contract. {hint(response)}")
