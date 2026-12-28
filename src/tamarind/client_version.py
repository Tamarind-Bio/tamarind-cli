"""The oldest tamarind-cli a server still answers in a shape this client can read.

The server names it on its responses as ``X-Tamarind-Min-Cli-Version``. A response that
doesn't match the generated contract is most often an outdated CLI, so that error says
which version the server needs and which one is installed (:func:`contract_mismatch`).
The header is remembered per server (scheme, host and port), so clients for two
environments in one process never read each other's minimum. An error raised after its
response was parsed (no response at hand) uses the server this thread heard from last.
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
_minimum_by_server: dict[str, str] = {}
_last = threading.local()


def installed() -> str:
    from . import __version__

    return __version__


def _server(response: Any) -> str | None:
    try:
        url = response.request.url
        return f"{url.scheme}://{url.netloc.decode('ascii', 'replace')}"
    except (AttributeError, RuntimeError, TypeError):
        return None


def record(response: Any) -> None:
    """Remember the server's minimum client version from ``response`` (an ``httpx`` response
    with its request), and that this thread heard from that server last. A missing or
    malformed value leaves the server's last one in place."""
    server = _server(response)
    if server is None:
        return
    _last.server = server
    try:
        value = response.headers.get(HEADER)
    except (AttributeError, TypeError):
        return
    if not isinstance(value, str):
        return
    value = value.strip().lstrip("vV")
    if not _VERSION.match(value):
        return
    with _lock:
        _minimum_by_server[server] = value


def minimum(response: Any = None) -> str | None:
    """The minimum version the server of ``response`` named (the server this thread heard
    from last when no response is given), if it named one."""
    server = _server(response) if response is not None else getattr(_last, "server", None)
    if server is None:
        return None
    with _lock:
        return _minimum_by_server.get(server)


def reset() -> None:
    """Forget every recorded minimum (tests)."""
    with _lock:
        _minimum_by_server.clear()
    _last.__dict__.clear()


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
    need = minimum(response)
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


def with_upgrade_hint(error: TamarindError, response: Any) -> TamarindError:
    """``error`` (from ``response``) with the upgrade sentence added when that server named a
    minimum client version newer than this one, so a request an outdated CLI sent that the
    server refused says why."""
    record(response)
    need = minimum(response)
    if need is not None and is_older(installed(), need):
        error.message = f"{error.message} {hint(response)}"
    return error


def contract_mismatch(product: str, response: Any = None) -> TamarindError:
    """The error for a ``product`` response ("Custom Tools", "Pipelines") that didn't match
    the generated contract, with the upgrade hint."""
    return TamarindError(f"{product} response did not match the generated contract. {hint(response)}")
