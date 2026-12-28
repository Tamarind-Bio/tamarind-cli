"""The server's minimum client version (``X-Tamarind-Min-Cli-Version``) in contract errors."""

from __future__ import annotations

import httpx
import pytest
import respx

from tamarind import Tamarind, __version__, client_version
from tamarind.errors import TamarindError

BASE = "https://api.test/"


@pytest.fixture(autouse=True)
def _forget_minimum():
    client_version.reset()
    yield
    client_version.reset()


def _tool() -> dict:
    # Missing every required field: the response can't match the generated contract.
    return {"name": "example"}


@respx.mock
def test_a_mismatch_names_the_version_the_server_needs() -> None:
    respx.get(f"{BASE}custom-tools/example", params__eq={}).mock(
        return_value=httpx.Response(200, json=_tool(), headers={client_version.HEADER: "99.0.0"})
    )

    with Tamarind(api_key="key", api_base=BASE) as client:
        with pytest.raises(TamarindError) as raised:
            client.custom_tools.get("example")

    message = raised.value.message
    assert "did not match the generated contract" in message
    assert f"needs tamarind-cli >= 99.0.0 (you have {__version__})" in message
    assert "pip install -U tamarind-cli" in message


@respx.mock
def test_a_mismatch_without_the_header_still_hints_at_an_upgrade() -> None:
    respx.get(f"{BASE}custom-tools/example", params__eq={}).mock(
        return_value=httpx.Response(200, json=_tool())
    )

    with Tamarind(api_key="key", api_base=BASE) as client:
        with pytest.raises(TamarindError) as raised:
            client.custom_tools.get("example")

    message = raised.value.message
    assert f"tamarind-cli {__version__} is older than the server" in message
    assert "pip install -U tamarind-cli" in message


@respx.mock
def test_an_api_error_after_the_server_named_a_newer_minimum_says_to_upgrade() -> None:
    respx.get(f"{BASE}custom-tools/example", params__eq={}).mock(
        return_value=httpx.Response(
            422,
            json={"detail": "settings.foo is not allowed"},
            headers={client_version.HEADER: "99.1"},
        )
    )

    with Tamarind(api_key="key", api_base=BASE) as client:
        with pytest.raises(TamarindError) as raised:
            client.custom_tools.get("example")

    assert "needs tamarind-cli >= 99.1" in raised.value.message


def _response(url: str, status: int = 200, minimum: str | None = None) -> httpx.Response:
    headers = {client_version.HEADER: minimum} if minimum is not None else {}
    return httpx.Response(status, headers=headers, request=httpx.Request("GET", url))


def test_a_current_client_is_not_told_to_upgrade() -> None:
    response = _response("https://api.test/x", minimum="0.0.1")

    assert "not a version mismatch" in client_version.hint(response)
    error = client_version.with_upgrade_hint(TamarindError("refused"), response)
    assert error.message == "refused"


def test_each_server_keeps_its_own_minimum() -> None:
    # Staging asks for a newer client; production doesn't name one. A production error must
    # not repeat staging's requirement, whichever answered last.
    client_version.record(_response("https://staging.test/x", minimum="99.0"))
    production = _response("https://prod.test/x", 422)

    assert client_version.minimum(production) is None
    assert "99.0" not in client_version.hint(production)
    error = client_version.with_upgrade_hint(TamarindError("refused"), production)
    assert error.message == "refused"
    # Without a response, the server this thread heard from last (production) answers.
    assert client_version.minimum() is None


@pytest.mark.parametrize("value", ["", "latest", "1.x", "1.2.3.4.5"])
def test_a_malformed_header_is_ignored(value: str) -> None:
    client_version.record(_response("https://api.test/x", minimum=value))

    assert client_version.minimum() is None


def test_versions_compare_numerically() -> None:
    assert client_version.is_older("0.9.1", "0.10.0") is True
    assert client_version.is_older("0.10.0", "0.9.1") is False
    assert client_version.is_older("1.0", "1.0.0") is False
    assert client_version.is_older("dev", "1.0") is None
