"""Benchmarks, agent builder and molecule properties: the SDK methods and CLI commands for
the v1 operations added with them, the results CSV (Bearer, signed redirect), the two
benchmark refusal hints, and `-o` for a non-JSON answer."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
import respx
from typer.testing import CliRunner

from conftest import remember_v1, turn_v1_on
from tamarind._v1 import ProblemError, Tamarind
from tamarind._v1 import switch
from tamarind.cli.main import app
from tamarind.errors import ExitCode, TamarindError, ValidationError

BASE = "https://api.test.tamarind.bio"
SIGNED = "https://owner-bucket.s3.amazonaws.com/results/b1.csv?X-Amz-Signature=sig"
runner = CliRunner()


def problem(status: int, code: str, detail: str = "x") -> dict[str, Any]:
    return {"type": f"https://docs.tamarind.bio/errors/{code}", "title": "x", "status": status,
            "code": code, "detail": detail, "requestId": "req_1"}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Tamarind:
    monkeypatch.delenv("TAMARIND_V1_API_BASE", raising=False)
    sdk = Tamarind("test-key", base_url=BASE)
    sdk._transport._sleep = lambda seconds: None  # type: ignore[attr-defined]
    return sdk


# -- SDK: one method per operation ---------------------------------------------------

BENCHMARK_CALLS = [
    ("list", (), {"scope": "public", "limit": 5}, "GET", "/benchmarks"),
    ("create", ({"name": "b"},), {}, "POST", "/benchmarks"),
    ("validate", ({"name": "b"},), {}, "POST", "/benchmarks/validate"),
    ("update", ({"benchmarkId": "b1"},), {}, "POST", "/benchmarks/update"),
    ("get", ("public:poisk",), {}, "GET", "/benchmarks/public:poisk"),
    ("delete", ("b1",), {}, "DELETE", "/benchmarks/b1"),
    ("estimate", ("b1",), {}, "POST", "/benchmarks/b1/estimate"),
    ("run", ("b1",), {"body": {"retry": True}}, "POST", "/benchmarks/b1/run"),
    ("stop_run", ("b1", "r1"), {}, "POST", "/benchmarks/b1/runs/r1/stop"),
    ("results", ("b1",), {}, "GET", "/benchmarks/b1/results"),
    ("leaderboards", (), {}, "GET", "/benchmarks/leaderboards"),
]
AGENT_BUILDER_CALLS = [
    ("get_catalog", (), {}, "GET", "/agent-builder/catalog"),
    ("list_agents", (), {}, "GET", "/agent-builder/agents"),
    ("create_agent", ({"name": "a"},), {}, "POST", "/agent-builder/agents"),
    ("get_agent", ("a1",), {"version": 2}, "GET", "/agent-builder/agents/a1"),
    ("update_agent", ("a1", {"name": "a"}), {}, "PATCH", "/agent-builder/agents/a1"),
    ("validate_agent", ({"agentId": "a1"},), {}, "POST", "/agent-builder/agents/validate"),
    ("list_agent_versions", ("a1",), {}, "GET", "/agent-builder/agents/a1/versions"),
    ("publish_agent", ("a1", {"version": 2}), {}, "POST", "/agent-builder/agents/a1/publish"),
    ("unpublish_agent", ("a1", {}), {}, "POST", "/agent-builder/agents/a1/unpublish"),
    ("get_tamarind_agent", (), {}, "GET", "/agent-builder/tamarind-agent"),
    ("update_tamarind_agent", ({},), {}, "PUT", "/agent-builder/tamarind-agent"),
    ("list_skills", (), {}, "GET", "/agent-builder/skills"),
    ("create_skill", ({"name": "s"},), {}, "POST", "/agent-builder/skills"),
    ("get_skill", ("s1",), {}, "GET", "/agent-builder/skills/s1"),
    ("update_skill", ("s1", {"name": "s"}), {}, "PUT", "/agent-builder/skills/s1"),
    ("validate_skill", ({"files": {}},), {}, "POST", "/agent-builder/skills/validate"),
    ("list_skill_versions", ("s1",), {}, "GET", "/agent-builder/skills/s1/versions"),
]


@respx.mock
@pytest.mark.parametrize("name,args,kwargs,method,path", BENCHMARK_CALLS)
def test_each_benchmarks_method_sends_its_operation(client, name, args, kwargs, method, path):
    route = respx.route(method=method, url=f"{BASE}{path}").mock(
        return_value=httpx.Response(204) if method == "DELETE" else httpx.Response(200, json={"ok": 1})
    )
    getattr(client.benchmarks, name)(*args, **kwargs)
    assert route.call_count == 1


@respx.mock
@pytest.mark.parametrize("name,args,kwargs,method,path", AGENT_BUILDER_CALLS)
def test_each_agent_builder_method_sends_its_operation(client, name, args, kwargs, method, path):
    route = respx.route(method=method, url=f"{BASE}{path}").mock(
        return_value=httpx.Response(200, json={"ok": 1})
    )
    getattr(client.agent_builder, name)(*args, **kwargs)
    assert route.call_count == 1


@respx.mock
def test_update_molecule_properties_patches_the_properties(client):
    route = respx.patch(f"{BASE}/molecules/properties").mock(
        return_value=httpx.Response(200, json={"updated": 1})
    )
    assert client.molecules.update_properties({"updates": []}) == {"updated": 1}
    assert json.loads(route.calls[0].request.content) == {"updates": []}


def test_sub_organizations_are_gone(client):
    assert not hasattr(client.organization, "list_sub_organizations")


@respx.mock
def test_results_filters_go_on_the_query(client):
    route = respx.get(f"{BASE}/benchmarks/public:poisk/results").mock(
        return_value=httpx.Response(200, json={"resultSchema": [], "statistics": {}, "items": [], "nextCursor": None})
    )
    client.benchmarks.results("public:poisk", models=["boltz", "chai"], metrics=["iptm"], limit=1000, target="t1")
    params = route.calls[0].request.url.params
    assert params.get_list("models") == ["boltz", "chai"]
    assert params.get_list("metrics") == ["iptm"]
    assert params["limit"] == "1000" and params["target"] == "t1"


@respx.mock
def test_leaderboards_filters_go_on_the_query(client):
    route = respx.get(f"{BASE}/benchmarks/leaderboards").mock(
        return_value=httpx.Response(200, json={"items": [], "withheld": 0})
    )
    assert client.benchmarks.leaderboards(scope="public", task="design", tool="boltz", limit=5) == {
        "items": [], "withheld": 0}
    params = route.calls[0].request.url.params
    assert (params["scope"], params["task"], params["tool"], params["limit"]) == ("public", "design", "boltz", "5")


@respx.mock
def test_paginate_follows_results_pages(client):
    pages = [
        {"resultSchema": [], "statistics": {}, "items": [{"row": 1}], "nextCursor": "c2"},
        {"resultSchema": [], "statistics": {}, "items": [{"row": 2}], "nextCursor": None},
    ]
    route = respx.get(f"{BASE}/benchmarks/b1/results").mock(
        side_effect=[httpx.Response(200, json=page) for page in pages]
    )
    assert list(Tamarind.paginate(client.benchmarks.results, "b1", limit=1)) == [{"row": 1}, {"row": 2}]
    assert route.calls[1].request.url.params["cursor"] == "c2"


# -- idempotency and repeat safety -------------------------------------------------

@respx.mock
def test_create_update_and_run_get_an_idempotency_key_reused_on_retry(client):
    for method, path, call in [
        ("POST", "/benchmarks", lambda: client.benchmarks.create({"name": "b"})),
        ("POST", "/benchmarks/update", lambda: client.benchmarks.update({"benchmarkId": "b1"})),
        ("POST", "/benchmarks/b1/run", lambda: client.benchmarks.run("b1")),
    ]:
        route = respx.route(method=method, url=f"{BASE}{path}").mock(
            side_effect=[httpx.ReadTimeout("lost"), httpx.Response(200, json={"ok": 1})]
        )
        call()
        keys = [c.request.headers["idempotency-key"] for c in route.calls]
        assert len(keys) == 2 and keys[0] == keys[1] and keys[0]


@respx.mock
def test_a_callers_idempotency_key_is_sent(client):
    route = respx.post(f"{BASE}/benchmarks").mock(return_value=httpx.Response(201, json={}))
    client.benchmarks.create({"name": "b"}, idempotency_key="mine-1")
    assert route.calls[0].request.headers["idempotency-key"] == "mine-1"


@respx.mock
def test_validate_estimate_and_stop_run_are_repeated_after_a_lost_answer_but_delete_is_not(client):
    for path, call in [
        ("/benchmarks/validate", lambda: client.benchmarks.validate({"name": "b"})),
        ("/benchmarks/b1/estimate", lambda: client.benchmarks.estimate("b1")),
        ("/benchmarks/b1/runs/r1/stop", lambda: client.benchmarks.stop_run("b1", "r1")),
    ]:
        route = respx.post(f"{BASE}{path}").mock(
            side_effect=[httpx.ReadTimeout("lost"), httpx.Response(200, json={"ok": 1})]
        )
        assert call() == {"ok": 1} and route.call_count == 2
    delete = respx.delete(f"{BASE}/benchmarks/b1").mock(side_effect=[httpx.ReadTimeout("lost")])
    with pytest.raises(TamarindError):
        client.benchmarks.delete("b1")
    assert delete.call_count == 1


@respx.mock
def test_agent_and_skill_validate_are_repeated_after_a_lost_answer_but_a_create_is_not(client):
    checked = {"ok": True, "problems": []}
    for path, call in [
        ("/agent-builder/agents/validate", lambda: client.agent_builder.validate_agent({"agentId": "a1"})),
        ("/agent-builder/skills/validate", lambda: client.agent_builder.validate_skill({"files": {}})),
    ]:
        route = respx.post(f"{BASE}{path}").mock(
            side_effect=[httpx.ReadTimeout("lost"), httpx.Response(200, json=checked)]
        )
        assert call() == checked and route.call_count == 2
    create = respx.post(f"{BASE}/agent-builder/agents").mock(side_effect=[httpx.ReadTimeout("lost")])
    with pytest.raises(TamarindError):
        client.agent_builder.create_agent({"name": "a"})
    assert create.call_count == 1


@respx.mock
def test_versions_come_back_whole(client):
    versions = {"versions": [{"version": 2, "created_at": "2026-12-01T00:00:00Z", "created_by": "u1"}]}
    respx.get(f"{BASE}/agent-builder/agents/a1/versions").mock(return_value=httpx.Response(200, json=versions))
    respx.get(f"{BASE}/agent-builder/skills/s1/versions").mock(return_value=httpx.Response(200, json=versions))
    assert client.agent_builder.list_agent_versions("a1") == versions
    assert client.agent_builder.list_skill_versions("s1") == versions


# -- the results CSV ----------------------------------------------------------------

@respx.mock
def test_json_results_send_the_key_as_x_api_key(client):
    route = respx.get(f"{BASE}/benchmarks/b1/results").mock(
        return_value=httpx.Response(200, json={"items": [], "nextCursor": None})
    )
    client.benchmarks.results("b1")
    request = route.calls[0].request
    assert request.headers["x-api-key"] == "test-key" and "authorization" not in request.headers


@respx.mock
def test_csv_results_send_the_key_as_bearer_and_come_back_as_bytes(client):
    route = respx.get(f"{BASE}/benchmarks/public:poisk/results").mock(
        return_value=httpx.Response(200, content=b"model,score\nboltz,0.9\n", headers={"content-type": "text/csv"})
    )
    assert client.benchmarks.results("public:poisk", format_="csv") == b"model,score\nboltz,0.9\n"
    request = route.calls[0].request
    assert request.url.params["format"] == "csv"
    assert request.headers["authorization"] == "Bearer test-key"
    assert "x-api-key" not in request.headers


@respx.mock
def test_a_big_csv_is_fetched_from_its_signed_link_without_credentials(client):
    api = respx.get(f"{BASE}/benchmarks/b1/results").mock(
        return_value=httpx.Response(303, headers={"location": SIGNED})
    )
    storage = respx.get(SIGNED).mock(
        return_value=httpx.Response(200, content=b"a,b\n1,2\n", headers={"content-type": "text/csv"})
    )
    assert client.benchmarks.results("b1", format_="csv") == b"a,b\n1,2\n"
    assert api.calls[0].request.headers["authorization"] == "Bearer test-key"
    sent = storage.calls[0].request.headers
    assert "authorization" not in sent and "x-api-key" not in sent
    assert "test-key" not in str(dict(sent))


@respx.mock
def test_a_signed_link_that_isnt_https_is_refused(client):
    respx.get(f"{BASE}/benchmarks/b1/results").mock(
        return_value=httpx.Response(303, headers={"location": "http://plain.example/b1.csv"})
    )
    plain = respx.get("http://plain.example/b1.csv").mock(return_value=httpx.Response(200, content=b"x"))
    with pytest.raises(TamarindError, match="isn't HTTPS"):
        client.benchmarks.results("b1", format_="csv")
    assert plain.call_count == 0


@respx.mock
def test_a_redirect_on_json_results_is_an_error_not_followed(client):
    respx.get(f"{BASE}/benchmarks/b1/results").mock(
        return_value=httpx.Response(303, headers={"location": SIGNED})
    )
    storage = respx.get(SIGNED).mock(return_value=httpx.Response(200, content=b"x"))
    with pytest.raises(ProblemError):
        client.benchmarks.results("b1")
    assert storage.call_count == 0


@respx.mock
def test_a_service_accounts_token_goes_as_bearer_and_is_renewed_once_on_401():
    from tamarind.oauth import ClientCredentials

    tokens = iter(["tok-1", "tok-2"])
    credentials = ClientCredentials("cid", "secret", token_url="https://app.test/api/oauth/token")
    respx.post("https://app.test/api/oauth/token").mock(
        side_effect=lambda request: httpx.Response(200, json={"access_token": next(tokens), "expires_in": 3600})
    )
    route = respx.get(f"{BASE}/benchmarks/b1/results").mock(
        side_effect=[
            httpx.Response(401, json=problem(401, "invalid_api_key")),
            httpx.Response(200, content=b"a\n", headers={"content-type": "text/csv"}),
        ]
    )
    sdk = Tamarind(base_url=BASE, credentials=credentials)
    assert sdk.benchmarks.results("b1", format_="csv") == b"a\n"
    assert [c.request.headers["authorization"] for c in route.calls] == ["Bearer tok-1", "Bearer tok-2"]
    assert all("x-api-key" not in c.request.headers for c in route.calls)


# -- refusal hints ------------------------------------------------------------------

@respx.mock
def test_not_found_on_a_benchmarks_route_says_benchmarks_arent_enabled(client):
    respx.get(f"{BASE}/benchmarks").mock(return_value=httpx.Response(404, json=problem(404, "not_found")))
    with pytest.raises(ProblemError) as caught:
        client.benchmarks.list()
    assert "Benchmarks aren't enabled for this account." in str(caught.value)
    assert caught.value.exit_code == ExitCode.NOT_FOUND


@respx.mock
def test_not_found_on_leaderboards_says_benchmarks_arent_enabled(client):
    respx.get(f"{BASE}/benchmarks/leaderboards").mock(return_value=httpx.Response(404, json=problem(404, "not_found")))
    with pytest.raises(ProblemError) as caught:
        client.benchmarks.leaderboards()
    assert "Benchmarks aren't enabled for this account." in str(caught.value)


@respx.mock
def test_not_found_on_a_public_board_also_names_the_board(client):
    respx.get(f"{BASE}/benchmarks/public:nope").mock(return_value=httpx.Response(404, json=problem(404, "not_found")))
    with pytest.raises(ProblemError, match="no public benchmark 'public:nope'"):
        client.benchmarks.get("public:nope")


@respx.mock
def test_an_unknown_benchmark_keeps_its_own_message(client):
    respx.get(f"{BASE}/benchmarks/b9").mock(
        return_value=httpx.Response(404, json=problem(404, "benchmark_not_found", "No benchmark b9."))
    )
    with pytest.raises(ProblemError) as caught:
        client.benchmarks.get("b9")
    assert str(caught.value) == "404 benchmark_not_found: No benchmark b9."


@respx.mock
def test_redirect_needs_bearer_explains_itself(client):
    respx.get(f"{BASE}/benchmarks/b1/results").mock(
        return_value=httpx.Response(422, json=problem(422, "redirect_needs_bearer"))
    )
    with pytest.raises(ProblemError, match="Authorization: Bearer"):
        client.benchmarks.results("b1", extra_headers={"Accept": "text/csv"})


# -- the public client: v1 only -----------------------------------------------------

@respx.mock
def test_public_client_sends_nothing_when_v1_is_off(monkeypatch, tmp_path):
    import tamarind
    from tamarind._v1.switch import V1NotEnabledError

    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.setattr(switch, "probe", lambda *args, **kwargs: False)
    benchmarks = respx.route(url__regex=r".*/benchmarks.*").mock(return_value=httpx.Response(200, json={}))
    client = tamarind.Tamarind(api_key="k", api_base="https://app.tamarind.bio/api/")
    with pytest.raises(V1NotEnabledError):
        client.benchmarks.list()
    with pytest.raises(V1NotEnabledError):
        client.agent_builder.list_agents()
    assert benchmarks.call_count == 0


# -- CLI ---------------------------------------------------------------------------

class Recorder:
    """A stand-in v1 SDK client: records calls and answers from a table."""

    def __init__(self) -> None:
        self.answers: dict[str, Any] = {}
        self.calls: list[tuple[str, tuple, dict]] = []

    def __enter__(self) -> "Recorder":
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    def close(self) -> None:
        return None

    def __getattr__(self, name: str) -> "_Path":
        return _Path(self, (name,))

    def paginate(self, method: "_Path", *args: Any, **params: Any):
        cursor = params.pop("cursor", None)
        while True:
            page = method(*args, cursor=cursor, **params)
            yield from page.get("items") or []
            cursor = page.get("nextCursor")
            if not cursor:
                return


class _Path:
    def __init__(self, root: Recorder, path: tuple[str, ...]) -> None:
        self.root, self.path = root, path

    def __getattr__(self, name: str) -> "_Path":
        return _Path(self.root, self.path + (name,))

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        name = ".".join(self.path)
        self.root.calls.append((name, args, kwargs))
        answer = self.root.answers.get(name)
        return answer(*args, **kwargs) if callable(answer) else answer


@pytest.fixture
def v1(monkeypatch, tmp_path):
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("TAMARIND_API_KEY", "test-key")
    monkeypatch.delenv("TAMARIND_API", raising=False)
    recorder = Recorder()
    turn_v1_on(monkeypatch, client=recorder)
    remember_v1(tmp_path, "test-key")
    return recorder


def test_cli_results_csv_goes_to_stdout_as_it_came(v1):
    v1.answers["benchmarks.results"] = b"model,score\nboltz,0.9\n"
    res = runner.invoke(app, ["--json", "benchmarks", "results", "public:poisk", "--format", "csv"])
    assert res.exit_code == 0, res.output
    assert res.stdout_bytes == b"model,score\nboltz,0.9\n"
    name, args, kwargs = v1.calls[-1]
    assert (name, args, kwargs) == ("benchmarks.results", ("public:poisk",), {"format_": "csv"})


def test_cli_results_csv_saved_with_output(v1, tmp_path):
    v1.answers["benchmarks.results"] = b"a,b\n1,2\n"
    target = tmp_path / "poisk.csv"
    res = runner.invoke(
        app,
        ["--json", "benchmarks", "results", "public:poisk", "--format", "csv", "--models", "boltz",
         "--models", "chai", "-o", str(target)],
    )
    assert res.exit_code == 0, res.output
    assert target.read_bytes() == b"a,b\n1,2\n"
    assert json.loads(res.stdout) == {"path": str(target), "bytes": 8}
    assert v1.calls[-1][2] == {"format_": "csv", "models": ["boltz", "chai"]}


def test_cli_output_saves_a_json_answer_too(v1, tmp_path):
    v1.answers["benchmarks.results"] = {"items": [{"row": 1}], "nextCursor": None}
    target = tmp_path / "page.json"
    res = runner.invoke(app, ["--json", "benchmarks", "results", "b1", "-o", str(target)])
    assert res.exit_code == 0, res.output
    assert json.loads(target.read_text()) == {"items": [{"row": 1}], "nextCursor": None}


def test_cli_output_refuses_a_directory(v1, tmp_path):
    v1.answers["benchmarks.results"] = b"a\n"
    res = runner.invoke(app, ["--json", "benchmarks", "results", "b1", "--format", "csv", "-o", str(tmp_path)])
    assert isinstance(res.exception, ValidationError) and res.exception.exit_code == ExitCode.VALIDATION


def test_cli_list_all_pages(v1):
    pages = iter([{"items": [{"id": "b1"}], "nextCursor": "c"}, {"items": [{"id": "b2"}], "nextCursor": None}])
    v1.answers["benchmarks.list"] = lambda **kwargs: next(pages)
    res = runner.invoke(app, ["--json", "benchmarks", "list", "--scope", "public", "--all"])
    assert res.exit_code == 0, res.output
    assert [item["id"] for item in json.loads(res.stdout)["items"]] == ["b1", "b2"]


def test_cli_leaderboards_sends_only_the_filters_given(v1):
    v1.answers["benchmarks.leaderboards"] = {"items": [{"benchmarkId": "public:poisk"}], "withheld": 0}
    res = runner.invoke(app, ["--json", "benchmarks", "leaderboards", "--scope", "public", "--tool", "boltz",
                              "--limit", "5"])
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout) == {"items": [{"benchmarkId": "public:poisk"}], "withheld": 0}
    assert v1.calls[-1] == ("benchmarks.leaderboards", (), {"scope": "public", "tool": "boltz", "limit": 5})
    assert runner.invoke(app, ["--json", "benchmarks", "leaderboards"]).exit_code == 0
    assert v1.calls[-1] == ("benchmarks.leaderboards", (), {})
    # Not paged: no cursor to follow.
    assert runner.invoke(app, ["--json", "benchmarks", "leaderboards", "--all"]).exit_code == ExitCode.USAGE


def test_cli_create_takes_a_definition_file_and_an_idempotency_key(v1, tmp_path):
    v1.answers["benchmarks.create"] = {"benchmark": {"id": "b1"}}
    definition = tmp_path / "bench.json"
    definition.write_text(json.dumps({"name": "throwaway", "autoRun": False}))
    res = runner.invoke(app, ["--json", "benchmarks", "create", "--input", str(definition)])
    assert res.exit_code == 0, res.output
    name, args, kwargs = v1.calls[-1]
    assert name == "benchmarks.create" and kwargs["body"] == {"name": "throwaway", "autoRun": False}
    assert kwargs["idempotency_key"]


def test_cli_run_and_stop_run(v1):
    v1.answers["benchmarks.run"] = {"launch": {"runIds": ["r1"]}}
    v1.answers["benchmarks.stop_run"] = {"stopped": "r1"}
    assert runner.invoke(app, ["--json", "benchmarks", "run", "b1"]).exit_code == 0
    res = runner.invoke(app, ["--json", "benchmarks", "stop-run", "b1", "r1"])
    assert json.loads(res.stdout) == {"stopped": "r1"}
    assert v1.calls[-1][:2] == ("benchmarks.stop_run", ("b1", "r1"))


def test_cli_delete_asks_first(v1):
    res = runner.invoke(app, ["--json", "benchmarks", "delete", "b1"])
    assert res.exit_code != 0 and not v1.calls
    res = runner.invoke(app, ["--json", "benchmarks", "delete", "b1", "--yes"])
    assert res.exit_code == 0, res.output
    assert v1.calls[-1][:2] == ("benchmarks.delete", ("b1",))


def test_cli_agent_builder_commands(v1, tmp_path):
    v1.answers["agent_builder.get_agent"] = {"id": "a1", "version": 2}
    res = runner.invoke(app, ["--json", "agent-builder", "agents", "get", "a1", "--version", "2"])
    assert json.loads(res.stdout) == {"id": "a1", "version": 2}
    assert v1.calls[-1] == ("agent_builder.get_agent", ("a1",), {"version": 2})
    settings = tmp_path / "settings.json"
    settings.write_text("{}")
    v1.answers["agent_builder.update_tamarind_agent"] = {"ok": True}
    res = runner.invoke(app, ["--json", "agent-builder", "tamarind-agent", "update", "--input", str(settings)])
    assert res.exit_code == 0, res.output
    assert v1.calls[-1] == ("agent_builder.update_tamarind_agent", (), {"body": {}})
    v1.answers["agent_builder.list_skills"] = {"items": [], "nextCursor": None}
    assert runner.invoke(app, ["--json", "agent-builder", "skills", "list"]).exit_code == 0
    assert v1.calls[-1][0] == "agent_builder.list_skills"


def test_cli_agent_and_skill_validate_send_the_body_and_print_the_check(v1, tmp_path):
    agent = tmp_path / "agent.json"
    agent.write_text(json.dumps({"agentId": "a1", "definition": {"name": "a"}}))
    v1.answers["agent_builder.validate_agent"] = {"ok": False, "problems": ["x is not a tool you can run."]}
    res = runner.invoke(app, ["--json", "agent-builder", "agents", "validate", "--input", str(agent)])
    # A check that finds problems is still an answer, as `benchmarks validate` is.
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout) == {"ok": False, "problems": ["x is not a tool you can run."]}
    assert v1.calls[-1] == (
        "agent_builder.validate_agent", (), {"body": {"agentId": "a1", "definition": {"name": "a"}}}
    )
    v1.answers["agent_builder.validate_skill"] = {"ok": True, "problems": [], "name": "s"}
    res = runner.invoke(app, ["--json", "agent-builder", "skills", "validate", "--set", "skillId=s1"])
    assert res.exit_code == 0, res.output
    assert v1.calls[-1] == ("agent_builder.validate_skill", (), {"body": {"skillId": "s1"}})


def test_cli_agent_and_skill_versions_take_the_id(v1):
    versions = {"versions": [{"version": 2, "created_at": "2026-12-01T00:00:00Z", "created_by": "u1"}]}
    for group, operation, item in (("agents", "list_agent_versions", "a1"), ("skills", "list_skill_versions", "s1")):
        v1.answers[f"agent_builder.{operation}"] = versions
        res = runner.invoke(app, ["--json", "agent-builder", group, "versions", item])
        assert res.exit_code == 0, res.output
        assert json.loads(res.stdout) == versions
        assert v1.calls[-1] == (f"agent_builder.{operation}", (item,), {})
        # The whole list comes in one answer: no pages to collect.
        res = runner.invoke(app, ["--json", "agent-builder", group, "versions", item, "--all"])
        assert res.exit_code == ExitCode.USAGE


def test_cli_molecules_update_properties(v1, tmp_path):
    v1.answers["molecules.update_properties"] = {"updated": 2}
    res = runner.invoke(app, ["--json", "molecules", "update-properties", "--set", "updates=[]"])
    assert res.exit_code == 0, res.output
    assert v1.calls[-1] == ("molecules.update_properties", (), {"body": {"updates": []}})


def test_cli_org_sub_orgs_is_gone(v1):
    res = runner.invoke(app, ["--json", "org", "sub-orgs"])
    assert res.exit_code == ExitCode.USAGE
