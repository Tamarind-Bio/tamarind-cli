"""A v1 call sends the query parameters its caller set, and no others.

The server can tell a parameter that was sent from one that wasn't (``listMolecules``
refuses ``sequenceMatch`` outside ``mode=sequence``, and widens the scope of a node run's
list only when ``scope`` wasn't sent). So a default from the contract is documentation:
it is in the method's docs and never on the wire. Checked for every operation, so a
contract that gains one is covered without touching this file.
"""

from __future__ import annotations

import importlib
import inspect
import json
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import httpx
import pytest
from typer.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from sync_api_v1_contract import (  # noqa: E402
    _snake,
    document_defaults,
    load_contract,
    operations,
)

from tamarind._v1 import Tamarind  # noqa: E402
from tamarind._v1._generated.types import UNSET  # noqa: E402
from tamarind.cli.main import app  # noqa: E402
from tamarind.cli.v1 import manifest, sdk  # noqa: E402

from conftest import turn_v1_on  # noqa: E402
from test_api_v1_parity import _sdk_operations  # noqa: E402

BASE = "https://api.test"
DOCUMENT = load_contract((ROOT / "openapi/api-v1.yaml").read_bytes())
VALUES = {"integer": 1, "number": 1.0, "boolean": True, "array": []}


def _parameters(operation: dict[str, Any]) -> list[dict[str, Any]]:
    shared = DOCUMENT["components"]["parameters"]
    return [
        shared[p["$ref"].rsplit("/", 1)[-1]] if "$ref" in p else p
        for p in operation.get("parameters", [])
    ]


def _query(operation: dict[str, Any]) -> list[dict[str, Any]]:
    return [p for p in _parameters(operation) if p["in"] == "query"]


def _module(operation: dict[str, Any]) -> ModuleType:
    tag = re.sub(r"[^a-z0-9]+", "_", operation["tags"][0].lower())
    name = _snake(operation["operationId"])
    return importlib.import_module(f"tamarind._v1._generated.api.{tag}.{name}")


OPERATIONS = {op["operationId"]: (method, path, op) for method, path, op in operations(DOCUMENT)}
DEFAULTS = {
    name: {p["name"]: p["schema"]["default"] for p in _query(op) if "default" in p["schema"]}
    for name, (_method, _path, op) in OPERATIONS.items()
}
DEFAULTS = {name: found for name, found in DEFAULTS.items() if found}
# The contract says which operations get no SDK method (webhooks, the token endpoint).
METHODS = [name for name in DEFAULTS if not OPERATIONS[name][2].get("x-sdk-excluded")]


def _required_query(operation: dict[str, Any]) -> dict[str, Any]:
    return {
        p["name"]: (p["schema"].get("enum") or [VALUES.get(p["schema"].get("type"), "x")])[0]
        for p in _query(operation)
        if p.get("required")
    }


class Wire:
    """A v1 client whose requests are recorded, never sent."""

    def __init__(self) -> None:
        self.seen: list[httpx.Request] = []
        self.pages: list[dict[str, Any]] = []
        self.client = Tamarind(
            "k",
            base_url=BASE,
            max_retries=0,
            http_client=httpx.Client(transport=httpx.MockTransport(self._answer)),
        )

    def _answer(self, request: httpx.Request) -> httpx.Response:
        self.seen.append(request)
        page = self.pages.pop(0) if self.pages else {"items": [], "nextCursor": None}
        return httpx.Response(200, json=page)

    def sent(self) -> dict[str, str]:
        return dict(self.seen[-1].url.params)


@pytest.fixture
def wire() -> Wire:
    return Wire()


def _methods(client: Tamarind) -> dict[str, Any]:
    """Every SDK method, by the operation it calls."""
    by_module = {_snake(name): name for name in OPERATIONS}
    return {
        by_module[bound.operation.endpoint.__name__.rsplit(".", 1)[-1]]: bound
        for bound in _sdk_operations(client).values()
    }


def _call(bound: Any, operation: dict[str, Any], **query: Any) -> None:
    kwargs = {sdk.argument(name): value for name, value in query.items()}
    if bound.takes_body:
        kwargs["body"] = {}
    for parameter in _parameters(operation):
        if parameter["in"] == "header" and parameter.get("required"):
            kwargs[_snake(parameter["name"]).replace("-_", "_")] = "x"
    bound.raw(*["id"] * len(bound.operation.path), **kwargs)


def test_the_contract_has_defaults_to_leave_out() -> None:
    assert len(DEFAULTS) >= 31 and DEFAULTS["listMolecules"]["sequenceMatch"] == "subsequence"


@pytest.mark.parametrize("name", OPERATIONS)
def test_a_generated_call_has_no_default_of_its_own(name: str) -> None:
    """Every operation, with or without an SDK method (uploads, webhooks)."""
    signature = inspect.signature(_module(OPERATIONS[name][2])._get_kwargs)
    filled = {
        key: parameter.default
        for key, parameter in signature.parameters.items()
        if parameter.default not in (inspect.Parameter.empty, UNSET)
    }
    assert filled == {}


def test_every_sdk_method_sends_only_its_required_parameters(wire: Wire) -> None:
    extra = {}
    methods = _methods(wire.client)
    for name, bound in methods.items():
        required = _required_query(OPERATIONS[name][2])
        _call(bound, OPERATIONS[name][2], **required)
        if set(wire.sent()) - set(required):
            extra[name] = wire.sent()
    assert extra == {}
    assert set(METHODS) <= set(methods)


@pytest.mark.parametrize("name", METHODS)
def test_a_value_the_caller_set_is_sent_even_when_it_is_the_default(wire: Wire, name: str) -> None:
    operation = OPERATIONS[name][2]
    _call(_methods(wire.client)[name], operation, **_required_query(operation), **DEFAULTS[name])
    sent = wire.sent()
    for key, value in DEFAULTS[name].items():
        assert sent[key] == (str(value).lower() if isinstance(value, bool) else str(value)), key


@pytest.mark.parametrize("name", METHODS)
def test_the_default_is_in_the_methods_docs(wire: Wire, name: str) -> None:
    text = " ".join(_methods(wire.client)[name].__doc__.split())
    for key, value in DEFAULTS[name].items():
        entry = re.search(rf"\b{sdk.argument(key)} \([^()]*(?:\([^()]*\))?[^()]*\): (.*)", text)
        assert entry, key
        assert f"Default: {value!r}." in entry[1], key


# What the server treats differently when it is sent: `sequenceMatch` outside
# mode=sequence and `dir=desc` inside it are refused, and `scope` with a node run turns
# off the organization-wide list.
MOLECULE_LISTS: list[tuple[dict[str, Any], list[str], dict[str, str]]] = [
    ({"limit": 1}, ["--limit", "1"], {"limit": "1"}),
    (
        {"mode": "sequence", "search": "MKT", "limit": 1},
        ["--mode", "sequence", "--search", "MKT", "--limit", "1"],
        {"mode": "sequence", "search": "MKT", "limit": "1"},
    ),
    (
        {"mode": "sequence", "search": "MKT", "dir_": "desc", "sequence_match": "subsequence"},
        ["--mode", "sequence", "--search", "MKT", "--dir", "desc", "--sequence-match", "subsequence"],
        {"mode": "sequence", "search": "MKT", "dir": "desc", "sequenceMatch": "subsequence"},
    ),
    ({"node_run_id": "n"}, ["--node-run-id", "n"], {"nodeRunId": "n"}),
    (
        {"node_run_id": "n", "scope": "mine"},
        ["--node-run-id", "n", "--scope", "mine"],
        {"nodeRunId": "n", "scope": "mine"},
    ),
]


@pytest.fixture
def cli(monkeypatch, tmp_path, wire: Wire):
    """The CLI with v1 on, sending through ``wire``."""
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("TAMARIND_API_KEY", "test-key")
    monkeypatch.setenv("TAMARIND_V1_API_BASE", BASE)
    turn_v1_on(monkeypatch, factory=lambda http, **options: wire.client)
    return lambda *args: CliRunner().invoke(app, ["--json", *args])


@pytest.mark.parametrize(("arguments", "options", "sent"), MOLECULE_LISTS)
def test_a_molecule_list_sends_what_the_caller_set(
    wire: Wire, cli, arguments: dict[str, Any], options: list[str], sent: dict[str, str]
) -> None:
    wire.client.molecules.list(**arguments)
    assert wire.sent() == sent
    res = cli("molecules", "list", *options)
    assert res.exit_code == 0, res.output
    assert wire.seen[-1].url.path == "/molecules" and wire.sent() == sent


def test_none_is_not_sent(wire: Wire) -> None:
    wire.client.molecules.list(sequence_match=None, scope=None, limit=None)
    assert wire.sent() == {}


def test_paginate_adds_only_the_cursor(wire: Wire) -> None:
    wire.pages = [{"items": [1], "nextCursor": "c2"}, {"items": [2], "nextCursor": None}]
    assert list(wire.client.paginate(wire.client.molecules.list, node_run_id="n")) == [1, 2]
    assert [dict(request.url.params) for request in wire.seen] == [
        {"nodeRunId": "n"},
        {"nodeRunId": "n", "cursor": "c2"},
    ]


def test_a_cli_command_sends_only_the_options_given(wire: Wire, cli) -> None:
    for op in manifest.operations():
        if op["operationId"] not in METHODS:
            continue
        required = _required_query(OPERATIONS[op["operationId"]][2])
        sdk.invoke(wire.client, op, *["id"] * len(op["pathParams"]), **required)
        assert wire.sent() == {k: str(v) for k, v in required.items()}, op["operationId"]

    res = cli("molecules", "list")
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout)["items"] == []
    assert wire.seen[-1].url.path == "/molecules" and wire.sent() == {}


def test_the_contract_document_itself_is_left_alone() -> None:
    before = json.dumps(DOCUMENT, sort_keys=True, default=str)
    projected = document_defaults(DOCUMENT)
    assert json.dumps(DOCUMENT, sort_keys=True, default=str) == before
    limit = projected["components"]["parameters"]["Limit"]["schema"]
    assert "default" not in limit and limit["description"].endswith("Default: 50.")
