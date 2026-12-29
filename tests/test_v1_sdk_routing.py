"""The public SDK on v1: one client, today's signatures, v1 behind the server's switch."""

from __future__ import annotations

import base64
import json

import httpx
import pytest
import respx

from tamarind import Tamarind, rest
from tamarind._v1 import switch
from tamarind._v1.classic import APIProblem, NotFoundProblem, ValidationProblem
from tamarind._v1.errors import ProblemError
from tamarind._v1.switch import V1NotEnabledError
from tamarind.errors import APIError, AuthError, BudgetError, NotFoundError, UsageError, ValidationError
from tamarind.http import HTTPClient

from conftest import turn_v1_on

CLASSIC = "https://app.tamarind.bio/api/"
V1 = "https://api.tamarind.bio"
JOB = "job_0f8fad5b-d9cb-469f-a165-70867728950e"


def _problem(status: int, code: str) -> httpx.Response:
    return httpx.Response(
        status,
        json={"type": "about:blank", "title": code, "status": status, "code": code, "detail": f"{status} {code}"},
        headers={"content-type": "application/problem+json"},
    )


@pytest.fixture
def on(monkeypatch):
    monkeypatch.delenv("TAMARIND_V1_API_BASE", raising=False)
    monkeypatch.delenv("TAMARIND_API", raising=False)
    turn_v1_on(monkeypatch)


def test_tamarind_is_the_one_public_entry_point():
    import tamarind

    assert tamarind.__all__ == ["Tamarind", "__version__", "login"]
    assert "v1" not in dir(tamarind)


@respx.mock
def test_with_v1_off_todays_methods_are_classic_and_v1_is_never_called():
    classic = respx.post(f"{CLASSIC}submit-job").mock(return_value=httpx.Response(200, text="n1 submitted to queue."))
    v1 = respx.route(host="api.tamarind.bio")
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.jobs.submit("esmfold", {"sequence": "MK"}, name="n1") == "n1 submitted to queue."
    assert classic.called and not v1.called


@respx.mock
def test_with_v1_on_todays_submit_goes_to_v1_and_answers_as_classic(on):
    v1 = respx.post(f"{V1}/jobs").mock(
        return_value=httpx.Response(201, json={"kind": "job", "id": JOB, "name": "n1", "status": "In Queue"})
    )
    classic = respx.route(host="app.tamarind.bio")
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.jobs.submit("esmfold", {"sequence": "MK"}, name="n1") == "n1 submitted to queue."
    body = json.loads(v1.calls[0].request.content)
    assert body == {"kind": "job", "tool": "esmfold", "name": "n1", "settings": {"sequence": "MK"}}
    assert v1.calls[0].request.headers["idempotency-key"]
    assert not classic.called


@respx.mock
def test_tamarind_rest_with_a_callers_own_client_routes_too(on):
    respx.get(f"{V1}/jobs").mock(return_value=httpx.Response(200, json={"items": [], "nextCursor": None}))
    with HTTPClient(CLASSIC, "k") as client:
        assert rest.get_jobs(client, limit=5) == {
            "jobs": [], "statuses": {"Complete": 0, "In Queue": 0, "Running": 0, "Stopped": 0},
        }


@respx.mock
def test_v1_refusals_are_also_the_classic_error_class(on):
    respx.post(f"{V1}/jobs").mock(return_value=_problem(422, "unknown_field"))
    respx.get(f"{V1}/jobs").mock(return_value=_problem(404, "not_found"))
    respx.post(f"{V1}/jobs/validate").mock(return_value=_problem(503, "service_unavailable"))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(ValidationError) as invalid:
            client.jobs.submit("esmfold", {"sequnce": "MK"}, name="n1")
        assert isinstance(invalid.value, ProblemError) and isinstance(invalid.value, ValidationProblem)
        assert invalid.value.code == "unknown_field" and invalid.value.exit_code == 5
        with pytest.raises(NotFoundError) as missing:
            client.jobs.list(limit=1)
        assert isinstance(missing.value, NotFoundProblem) and missing.value.exit_code == 4
    with HTTPClient(CLASSIC, "k") as http:
        http._v1 = http._new_v1(max_retries=0)
        with pytest.raises(APIError) as down:
            rest.validate_job(http, job_name="n", job_type="esmfold", settings={})
        assert isinstance(down.value, APIProblem) and down.value.status_code == 503


WARNING = {"code": "boltz.modification-code", "severity": "warning", "detail": "Boltz stops on ptmResidue 'N'."}


@respx.mock
def test_validate_returns_v1s_warnings(on):
    route = respx.post(f"{V1}/jobs/validate").mock(
        side_effect=[
            httpx.Response(200, json={"valid": True, "checks": {}, "errors": [], "warnings": [WARNING], "name": "validation"}),
            httpx.Response(200, json={"valid": True, "checks": {}, "errors": [], "warnings": [], "name": "validation"}),
        ]
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.jobs.validate("boltz", {"sequence": "MK"}) == {
            "valid": True, "job_name": "validation", "warnings": [WARNING],
        }
        # today's keys only when v1 has no warning
        assert client.jobs.validate("boltz", {"sequence": "MK"}) == {"valid": True, "job_name": "validation"}
    assert route.call_count == 2


@respx.mock
def test_validate_batch_returns_each_rows_warnings(on):
    # v1 lists only the rows with an error or a warning: row 0 passed clean.
    respx.post(f"{V1}/jobs/validate").mock(
        return_value=httpx.Response(
            200,
            json={
                "valid": False, "count": 3, "validCount": 2, "errors": [], "resultsTruncated": False,
                "results": [
                    {"index": 1, "valid": True, "errors": [], "warnings": [WARNING]},
                    {
                        "index": 2, "valid": False, "warnings": [WARNING],
                        "errors": [{"code": "unknown_field", "pointer": "/settings/2/nonsense", "detail": "Unrecognized nonsense."}],
                    },
                ],
            },
        )
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        verdict = client.jobs.validate_batch("boltz", [{"sequence": "MK"}, {"sequence": "MKT"}, {"nonsense": 1}])
    assert verdict["valid"] is False and verdict["count"] == 3 and verdict["valid_count"] == 2
    assert verdict["results"][0] == {"index": 0, "valid": True}
    assert verdict["results"][1] == {"index": 1, "valid": True, "warnings": [WARNING]}
    assert verdict["results"][2] == {
        "index": 2, "valid": False, "error": "Unrecognized nonsense.",
        "errors": [{"rule": "unknown_field", "field": "nonsense", "message": "Unrecognized nonsense."}],
        "unrecognized_settings": ["nonsense"],
        "warnings": [WARNING],
    }


@respx.mock
def test_v1_only_operations_work_with_v1_on(on):
    route = respx.get(f"{V1}/projects").mock(
        return_value=httpx.Response(200, json={"items": [{"id": "p1"}], "nextCursor": None})
    )
    respx.get(f"{V1}/jobs/{JOB}").mock(return_value=httpx.Response(200, json={"id": JOB, "kind": "job"}))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.projects.list(limit=10)["items"] == [{"id": "p1"}]
        assert list(Tamarind.paginate(client.projects.list)) == [{"id": "p1"}]
        assert client.jobs.get(JOB)["id"] == JOB
    assert route.calls[0].request.url.params["limit"] == "10"


@respx.mock
def test_a_refusal_of_an_operation_only_v1_has_is_the_classic_error_class_too(on):
    # The same classes a refusal of today's methods has (the test above), so one `except` catches both.
    respx.get(f"{V1}/projects/prj_1").mock(return_value=_problem(404, "not_found"))
    respx.get(f"{V1}/jobs/{JOB}").mock(return_value=_problem(404, "not_found"))
    respx.post(f"{V1}/projects").mock(return_value=_problem(422, "invalid_request"))
    respx.get(f"{V1}/projects").mock(return_value=_problem(403, "forbidden"))
    respx.get(f"{V1}/me").mock(return_value=_problem(401, "invalid_api_key"))
    respx.get(f"{V1}/molecules").mock(return_value=_problem(403, "quota_exceeded"))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        for call in (lambda: client.projects.get("prj_1"), lambda: client.jobs.get(JOB)):
            with pytest.raises(NotFoundError) as missing:
                call()
            assert isinstance(missing.value, NotFoundProblem) and isinstance(missing.value, ProblemError)
            assert missing.value.code == "not_found" and missing.value.status == 404 and missing.value.exit_code == 4
        with pytest.raises(ValidationError) as invalid:
            client.projects.create(body={"name": ""})
        assert isinstance(invalid.value, ValidationProblem) and invalid.value.exit_code == 5
        with pytest.raises(APIError) as refused:
            client.projects.list()
        assert isinstance(refused.value, APIProblem) and refused.value.status_code == 403 and refused.value.exit_code == 1
        with pytest.raises(AuthError) as unknown:
            client.me.get()
        assert isinstance(unknown.value, ProblemError) and unknown.value.exit_code == 3
        with pytest.raises(BudgetError) as spent:
            client.molecules.list()
        assert isinstance(spent.value, ProblemError) and spent.value.exit_code == 8


def _named(kind: str, item_id: str) -> httpx.Response:
    item = {"id": item_id, "kind": kind, "name": "n1", "status": "Complete", "createdAt": "2026-11-24T00:00:00Z"}
    return httpx.Response(200, json={"items": [item], "nextCursor": None})


@pytest.mark.parametrize("choice", [{"paths": ["out/a.pdb", "out/b.pdb"]}, {"glob": "*.pdb"}])
@respx.mock
def test_results_paths_or_glob_choose_the_zips_files_on_v1(on, choice):
    respx.get(f"{V1}/jobs").mock(return_value=_named("job", JOB))
    route = respx.post(f"{V1}/jobs/{JOB}/results").mock(
        return_value=httpx.Response(200, json={"status": "ready", "downloadUrl": "https://s3.test/n1-some.zip"})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.jobs.results("n1", **choice) == "https://s3.test/n1-some.zip"
    assert json.loads(route.calls[0].request.content) == choice


@respx.mock
def test_results_without_paths_or_glob_asks_for_the_whole_zip(on):
    respx.get(f"{V1}/jobs").mock(return_value=_named("job", JOB))
    route = respx.post(f"{V1}/jobs/{JOB}/results").mock(
        return_value=httpx.Response(200, json={"status": "ready", "downloadUrl": "https://s3.test/n1.zip"})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.jobs.results("n1") == "https://s3.test/n1.zip"
    assert json.loads(route.calls[0].request.content) == {}


@respx.mock
def test_results_paths_of_a_pipeline_run_are_refused(on):
    respx.get(f"{V1}/jobs").mock(return_value=_named("pipeline", "run_1"))
    results = respx.post(url__regex=r".*/results$")
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(ValidationError, match="paths and glob take a job or a batch"):
            client.jobs.results("n1", glob="*.pdb")
    assert not results.called


@pytest.mark.parametrize(
    "choice, message",
    [
        ({"paths": ["a.pdb"], "glob": "*.pdb"}, "not both"),
        ({"paths": ["a.pdb"], "file_name": "a.pdb"}, "without file_name or pdbs_only"),
        ({"glob": "*.pdb", "pdbs_only": True}, "without file_name or pdbs_only"),
    ],
)
@respx.mock
def test_results_paths_and_glob_misused_are_refused_before_any_request(choice, message):
    everything = respx.route()
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(UsageError, match=message):
            client.jobs.results("n1", **choice)
    assert not everything.called


@respx.mock
def test_a_runs_results_zip_is_run_results(on):
    route = respx.post(f"{V1}/pipelines/runs/run_1/results").mock(
        return_value=httpx.Response(202, json={"status": "preparing"})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.pipelines.run_results("run_1") == {"status": "preparing"}
    assert route.calls[0].request.content == b""


@pytest.mark.parametrize("choice", [{"paths": ["a.pdb"]}, {"glob": "*.pdb"}])
@respx.mock
def test_rest_get_result_with_paths_or_glob_needs_v1(choice):
    everything = respx.route()
    with HTTPClient(CLASSIC, "k") as client:
        with pytest.raises(V1NotEnabledError, match="isn't enabled for this account yet"):
            rest.get_result(client, job_name="n1", **choice)
    assert not everything.called


def test_no_public_results_method_is_named_archive():
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert [name for name in dir(client.jobs) + dir(client.pipelines) if "archive" in name] == []


def test_every_v1_method_on_todays_resources_is_a_v1_operation():
    from tamarind import resources
    from tamarind._v1 import client as v1
    from tamarind._v1.public import _class, v1_method
    from tamarind.custom_tools import resources as custom_tools
    from tamarind.pipelines import resources as pipelines

    methods = [
        member
        for module in (resources, custom_tools, pipelines)
        for owner in vars(module).values()
        if isinstance(owner, type)
        for member in vars(owner).values()
        if isinstance(member, v1_method)
    ]
    assert len(methods) > 20
    for method in methods:
        assert isinstance(getattr(_class((method._resource,)), method._name, None), v1.Operation), method._name


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.projects.list(),
        lambda c: c.projects.notes.get("p1"),
        lambda c: c.me.get(),
        lambda c: c.jobs.get(JOB),
        lambda c: c.jobs.continue_(JOB, body={}),
        lambda c: c.tools.facets(),
        lambda c: c.files.get(path="a.pdb"),
        lambda c: c.pipelines.submit({}),
        lambda c: c.custom_tools.validate_config({}),
        lambda c: c.jobs.list(kind="batch"),
        lambda c: c.jobs.list(status=["Running"]),
        lambda c: c.jobs.results("n1", paths=["a.pdb"]),
        lambda c: c.jobs.results("n1", glob="*.pdb", organization=True),
        lambda c: c.pipelines.run_results("run_1"),
        lambda c: Tamarind.paginate(c.projects.list),
    ],
)
@respx.mock
def test_with_v1_off_v1_only_operations_send_nothing(call):
    everything = respx.route()
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(V1NotEnabledError, match="isn't enabled for this account yet") as refused:
            result = call(client)
            if hasattr(result, "__next__"):
                next(result)
    assert refused.value.exit_code == 2
    assert not everything.called


def test_without_a_key_a_v1_only_operation_says_so(monkeypatch):
    monkeypatch.delenv("TAMARIND_API_KEY", raising=False)
    with Tamarind(api_key=None, api_base=CLASSIC, profile="nobody") as client:
        with pytest.raises(AuthError, match="No API key"):
            client.projects.list()


@respx.mock
def test_after_no_first_answer_a_v1_only_request_still_goes_to_v1(monkeypatch):
    # The client's first question gets no answer, so it stays on classic (no API change
    # halfway). A request with parameters only v1 has asks again, and once v1 says yes it
    # is sent to v1: never to classic, which has none of those parameters.
    monkeypatch.delenv("TAMARIND_V1_API_BASE", raising=False)
    monkeypatch.delenv("TAMARIND_API", raising=False)
    answers = iter([None, True])
    monkeypatch.setattr(switch, "probe", lambda *args, **kwargs: next(answers))
    classic = respx.get(f"{CLASSIC}jobs").mock(return_value=httpx.Response(200, json={"jobs": []}))
    listed = respx.get(f"{V1}/jobs").mock(return_value=_named("job", JOB))
    zipped = respx.post(f"{V1}/jobs/{JOB}/results").mock(
        return_value=httpx.Response(200, json={"status": "ready", "downloadUrl": "https://s3.test/n1-some.zip"})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        client.jobs.list(status=["Running"])
        assert listed.calls[0].request.url.params["status"] == "Running"
        assert client.jobs.results("n1", glob="*.pdb") == "https://s3.test/n1-some.zip"
        assert json.loads(zipped.calls[0].request.content) == {"glob": "*.pdb"}
        client.jobs.list()  # nothing only v1 has: this client's API, classic
    assert classic.call_count == 1 and "status" not in classic.calls[0].request.url.params


@respx.mock
def test_jobs_list_v1_filters_reach_list_jobs(on):
    route = respx.get(f"{V1}/jobs").mock(return_value=httpx.Response(200, json={"items": [], "nextCursor": None}))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        client.jobs.list(kind="batch", status=["Running", "In Queue"], tool="boltz", limit=3)
        params = route.calls[0].request.url.params
        assert (params["kind"], params["status"], params["tool"], params["limit"]) == (
            "batch", "Running,In Queue", "boltz", "3",
        )
        client.jobs.list(kind="batch", organization=True)
        assert (route.calls[-1].request.url.params["kind"], route.calls[-1].request.url.params["scope"]) == (
            "batch", "org",
        )
        with pytest.raises(ValidationError, match="can't be combined"):
            client.jobs.list(kind="batch", job_name="n1")


@respx.mock
def test_pipeline_run_reads_go_to_the_v1_base(on):
    run = {
        "id": "run_1", "templateId": "t1", "templateVersion": None, "name": None, "source": "production", "failureReason": None,
        "status": "finished", "startedAt": "2026-11-19T00:00:00Z", "completedAt": None, "inputs": {},
        "nodeRuns": [],
    }
    v1 = respx.get(f"{V1}/pipelines/runs/run_1").mock(return_value=httpx.Response(200, json=run))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        # Classic names a run by its bare id; v1 by run_<id>. The answer keeps classic's.
        assert client.pipelines.get_run("1").id == "1"
        assert client.pipelines.get_run("run_1").id == "1"
    assert v1.call_count == 2


@respx.mock
def test_uploads_go_to_v1(on, tmp_path):
    local = tmp_path / "a.fasta"
    local.write_bytes(b">a\r\nMK\n")  # bytes as written, on every platform
    route = respx.post(f"{V1}/files").mock(
        return_value=httpx.Response(201, json={"file": {"path": "a.fasta"}, "upload": None})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.files.upload(local) == {"ok": True, "filename": "a.fasta", "bytes": 7}
    sent = json.loads(route.calls[0].request.content)
    assert sent["path"] == "a.fasta"
    assert base64.b64decode(sent["contentBase64"]) == b">a\r\nMK\n"  # unchanged, CR and all


def test_paginate_takes_only_v1_operations():
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(TypeError, match="v1 list operation"):
            Tamarind.paginate(client.jobs.list)


@respx.mock
def test_node_run_molecules_from_v1_are_read_in_classics_shape(on):
    run = {
        "id": "run_1", "templateId": "t1", "templateVersion": None, "name": None, "source": "production",
        "failureReason": None, "status": "finished", "startedAt": "2026-11-19T00:00:00Z", "completedAt": None,
        "inputs": {},
        "nodeRuns": [{
            "id": "nr_1", "nodeId": "dock", "label": "Dock", "nodeType": "tool", "status": "finished",
            "startedAt": None, "completedAt": None, "outputCount": 1, "jobsTotal": 1, "jobsComplete": 1,
            "outputGroup": None, "failureReason": None,
        }],
    }
    respx.get(f"{V1}/pipelines/runs/run_1").mock(return_value=httpx.Response(200, json=run))
    page = respx.get(f"{V1}/pipelines/runs/run_1/node-runs/nr_1/molecules").mock(
        return_value=httpx.Response(200, json={
            "items": [{"id": "mol_1", "name": "c1", "moleculeType": "protein", "sequence": "MK",
                       "scores": {"dock": {"score": -8.2}}, "hasStructure": True}],
            "nextCursor": "page-2", "inputGroupId": "grp_1", "inputGroupExact": True,
        })
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        molecules = client.pipelines.get_run("1").node_runs[0].molecules(limit=1)
    assert molecules.next_cursor == "page-2"
    assert [(m.complex_id, m.name, m.has_structure) for m in molecules.items] == [("mol_1", "c1", True)]
    assert page.calls[0].request.url.params["limit"] == "1"


@respx.mock
def test_uploads_send_the_callers_content_type_to_v1(on, tmp_path):
    local = tmp_path / "a.pdb"
    local.write_bytes(b"ATOM\n")
    route = respx.post(f"{V1}/files").mock(
        return_value=httpx.Response(201, json={"file": {"path": "a.pdb"}, "upload": None})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        client.files.upload(local, content_type="chemical/x-pdb")
    assert json.loads(route.calls[0].request.content)["contentType"] == "chemical/x-pdb"


@respx.mock
def test_files_list_with_folders_lists_them_as_classic_does(on):
    respx.get(f"{V1}/files").mock(return_value=httpx.Response(200, json={"items": [
        {"path": "runs", "type": "folder"},
        {"path": "a.pdb", "type": "file", "modifiedAt": "2026-11-19T01:00:00Z"},
        {"path": "b.zip", "type": "file", "modifiedAt": "2026-11-19T02:00:00Z"},
    ], "nextCursor": None}))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.files.list(include_folders=True) == ["runs/", "a.pdb"]
        assert client.files.list() == ["a.pdb"]


def test_an_async_request_asks_the_switch_off_the_event_loop(monkeypatch):
    import asyncio
    import threading
    import time

    from tamarind._v1 import switch

    main = threading.get_ident()
    seen: list[int] = []

    def slow_probe(*args, **kwargs):
        seen.append(threading.get_ident())
        time.sleep(0.2)
        return False

    monkeypatch.setattr(switch, "probe", slow_probe)
    monkeypatch.setattr(HTTPClient, "_classic_request_async", lambda self, *a, **k: asyncio.sleep(0, "answered"))

    async def run() -> tuple[str, int]:
        ticks = 0

        async def tick() -> None:
            nonlocal ticks
            while True:
                ticks += 1
                await asyncio.sleep(0.01)

        ticker = asyncio.create_task(tick())
        with HTTPClient(CLASSIC, "k") as client:
            answer = await client.request_async("GET", "custom-tools")
        ticker.cancel()
        return answer, ticks

    answer, ticks = asyncio.run(run())
    assert answer == "answered" and seen and seen[0] != main and ticks >= 5


@respx.mock
def test_same_path_v1_refusals_keep_todays_class_and_add_the_problem(on):
    from tamarind.errors import CustomToolNotFoundError

    respx.get(f"{V1}/custom-tools/missing", params__eq={}).mock(return_value=_problem(404, "custom_tool_not_found"))
    respx.get(f"{V1}/custom-tools/trial", params__eq={}).mock(return_value=_problem(403, "agent_trial_expired"))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(CustomToolNotFoundError) as missing:
            client.custom_tools.get("missing")
        assert isinstance(missing.value, ProblemError)
        assert (missing.value.code, missing.value.status, missing.value.exit_code) == ("custom_tool_not_found", 404, 4)
        with pytest.raises(AuthError) as trial:
            client.custom_tools.get("trial")
        assert isinstance(trial.value, ProblemError) and trial.value.exit_code == 3


@respx.mock
def test_classic_refusals_stay_classic(monkeypatch):
    from tamarind.errors import CustomToolNotFoundError

    respx.get(f"{CLASSIC}custom-tools/missing", params__eq={}).mock(return_value=_problem(404, "custom_tool_not_found"))
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        with pytest.raises(CustomToolNotFoundError) as missing:
            client.custom_tools.get("missing")
    assert not isinstance(missing.value, ProblemError)


def test_a_cancelled_async_request_leaves_no_v1_client_open(monkeypatch):
    import asyncio
    import threading

    from tamarind._v1 import switch

    release = threading.Event()
    done = threading.Event()

    def slow_probe(*args, **kwargs):
        release.wait(1)
        done.set()
        return True

    monkeypatch.setattr(switch, "probe", slow_probe)

    async def run(client: HTTPClient) -> None:
        task = asyncio.create_task(client.request_async("GET", "custom-tools"))
        await asyncio.sleep(0.05)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    client = HTTPClient(CLASSIC, "k")
    asyncio.run(run(client))
    client.close()
    release.set()
    assert done.wait(5)
    import time as _time

    _time.sleep(0.05)
    assert client._v1_raw is None


# -- rest.upload_file_url: classic's presigned link, from v1's uploadFile ------------------

SIGNED_PUT = "https://bucket.s3.amazonaws.com/u%40x.com/in/a.pdb?X-Amz-Signature=abc"


@respx.mock
def test_upload_file_url_is_v1s_signed_link_in_classics_fields(on):
    signed = respx.post(f"{V1}/files").mock(
        return_value=httpx.Response(201, json={
            "file": {"path": "in/a.pdb", "type": "file", "sizeBytes": 0, "modifiedAt": None},
            "upload": {"method": "PUT", "url": SIGNED_PUT, "headers": {"Content-Type": "chemical/x-pdb"}, "expiresAt": "2026-11-20T02:00:00Z"},
        })
    )
    respx.get(f"{V1}/me").mock(return_value=httpx.Response(200, json={"user": {"email": "u@x.com", "name": None, "isServiceAccount": False}}))
    classic = respx.post(f"{CLASSIC}getPresignedUploadUrl")
    with HTTPClient(CLASSIC, "k") as client:
        answer = rest.upload_file_url(client, filename="in/a.pdb", content_type="chemical/x-pdb", size_bytes=1234)
    # The same object classic signs ({email}/{path}); v1 has no headUrl or bucket.
    assert answer == {"uploadUrl": SIGNED_PUT, "key": "u@x.com/in/a.pdb"}
    # The caller's size, which v1 binds into the link.
    assert json.loads(signed.calls[0].request.content) == {"path": "in/a.pdb", "sizeBytes": 1234, "contentType": "chemical/x-pdb"}
    assert not classic.called


@respx.mock
def test_upload_file_url_always_signs_the_default_content_type(on):
    signed = respx.post(f"{V1}/files").mock(
        return_value=httpx.Response(201, json={"file": {"path": "a.bin"}, "upload": {"url": SIGNED_PUT, "headers": {}}})
    )
    respx.get(f"{V1}/me").mock(return_value=httpx.Response(200, json={"user": {"email": "u@x.com"}}))
    with HTTPClient(CLASSIC, "k") as client:
        rest.upload_file_url(client, filename="a.bin", size_bytes=3)
    # Classic always signs Content-Type; v1 signs it only when sent, so it is always sent.
    assert json.loads(signed.calls[0].request.content)["contentType"] == "application/octet-stream"


@respx.mock
def test_upload_file_url_with_v1_off_is_classics():
    classic = respx.post(f"{CLASSIC}getPresignedUploadUrl").mock(
        return_value=httpx.Response(200, json={"uploadUrl": SIGNED_PUT, "headUrl": "h", "key": "u@x.com/a.bin", "bucket": "b"})
    )
    v1 = respx.route(host="api.tamarind.bio")
    with HTTPClient(CLASSIC, "k") as client:
        answer = rest.upload_file_url(client, filename="a.bin")
    assert answer == {"uploadUrl": SIGNED_PUT, "headUrl": "h", "key": "u@x.com/a.bin", "bucket": "b"}
    assert json.loads(classic.calls[0].request.content) == {"filename": "a.bin", "contentType": "application/octet-stream"}
    assert not v1.called


@respx.mock
def test_upload_file_url_without_a_size_keeps_classics_link(on):
    # v1 binds the declared size into its link, so a caller that can't say the size (the helper's
    # signature before size_bytes) gets classic's link, which takes any size, instead of a v1 link
    # for a 0-byte file.
    classic = respx.post(f"{CLASSIC}getPresignedUploadUrl").mock(
        return_value=httpx.Response(200, json={"uploadUrl": SIGNED_PUT, "headUrl": "h", "key": "u@x.com/a.bin", "bucket": "b"})
    )
    v1_files = respx.post(f"{V1}/files")
    with HTTPClient(CLASSIC, "k") as client:
        answer = rest.upload_file_url(client, filename="a.bin")
    assert answer["uploadUrl"] == SIGNED_PUT
    assert classic.called
    assert not v1_files.called


def test_sign_upload_requires_the_file_size():
    from tamarind._v1.client import Files

    with pytest.raises(TypeError, match="size_bytes"):
        Files.sign_upload(object(), "a.bin")  # type: ignore[arg-type, call-arg]


@respx.mock
def test_upload_file_url_a_path_v1_refuses_is_its_error(on):
    respx.post(f"{V1}/files").mock(return_value=_problem(422, "validation_failed"))
    classic = respx.post(f"{CLASSIC}getPresignedUploadUrl")
    with HTTPClient(CLASSIC, "k") as client:
        with pytest.raises(ValidationError) as caught:
            rest.upload_file_url(client, filename="/lead.txt", size_bytes=3)
    assert isinstance(caught.value, ProblemError) and caught.value.code == "validation_failed"
    assert not classic.called


@respx.mock
def test_jobs_continue_reaches_continue_job(on):
    # The contract's name, `jobs.continue`, is a Python keyword: the public client spells it `continue_`.
    route = respx.post(f"{V1}/jobs/{JOB}/continue").mock(
        return_value=httpx.Response(202, json={"jobId": "job_new"})
    )
    with Tamarind(api_key="k", api_base=CLASSIC) as client:
        assert client.jobs.continue_(JOB, body={"settings": {}}) == {"jobId": "job_new"}
    assert json.loads(route.calls[0].request.content) == {"settings": {}}
