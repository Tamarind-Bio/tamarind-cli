"""The v1 switch: the server's answer on GET /me, the v1 base, and the caches."""

from __future__ import annotations

import json
import os
import stat

import httpx
import pytest
import respx
from typer.testing import CliRunner

from tamarind._v1 import switch
from tamarind._v1.errors import ProblemError
from tamarind.cli.main import app
from tamarind.errors import AuthError
from tamarind.http import HTTPClient

V1 = "https://api.tamarind.bio"


@pytest.fixture
def real_probe(monkeypatch):
    """Undo conftest's stub: these tests send the probe itself (to respx)."""
    monkeypatch.setattr(switch, "probe", _PROBE)


_PROBE = switch.probe


@pytest.mark.parametrize(
    "base, v1",
    [
        ("https://app.tamarind.bio/api", V1),
        ("https://app.tamarind.bio/api/", V1),
        ("https://mcp.tamarind.bio", V1),
        ("https://staging.tamarind.bio/api/", "https://api-staging.tamarind.bio"),
        ("https://mcp-staging.tamarind.bio", "https://api-staging.tamarind.bio"),
        ("http://localhost:3000/api", None),
        ("https://api.test/", None),
        ("not a url", None),
        (None, None),
    ],
)
def test_the_v1_base_is_the_classic_bases_environment(monkeypatch, base, v1):
    monkeypatch.delenv("TAMARIND_V1_API_BASE", raising=False)
    assert switch.v1_base_for(base) == v1


def test_the_override_points_any_base_elsewhere(monkeypatch):
    monkeypatch.setenv("TAMARIND_V1_API_BASE", "https://v1.test/")
    assert switch.v1_base_for("http://localhost:3000/api") == "https://v1.test"


@pytest.mark.parametrize(
    "answer, expected",
    [
        (httpx.Response(200, json={"user": {}, "clients": {"useV1": True}}), True),
        (httpx.Response(200, json={"user": {}, "clients": {"useV1": False}}), False),
        (httpx.Response(200, json={"user": {}, "clients": {"useV1": "true"}}), False),
        (httpx.Response(200, json={"user": {}, "clients": None}), False),
        (httpx.Response(200, json={"user": {}}), False),  # a backend not yet deployed
        (httpx.Response(200, json=["clients"]), False),
        (httpx.Response(200, text="<html>"), False),
        (httpx.Response(404, json={"code": "not_found"}), False),  # outside api-v1
        # A 401 that isn't v1's own problem document (a proxy in between) says nothing of the key.
        (httpx.Response(401, text="Unauthorized"), False),
        (httpx.Response(401, json={"message": "Unauthorized"}), False),
        (httpx.Response(302, headers={"location": "https://elsewhere.test/me"}), False),
        # No answer: the server failed or shed load, or nothing came back.
        (httpx.Response(503), None),
        (httpx.Response(500, json={"code": "internal_error"}), None),
        (httpx.Response(429, json={"code": "rate_limited"}), None),
        (httpx.ConnectError("no DNS"), None),
        (httpx.ReadTimeout("slow"), None),
    ],
)
@respx.mock
def test_only_an_explicit_true_means_v1(real_probe, answer, expected):
    route = respx.get(f"{V1}/me")
    route.side_effect = answer if isinstance(answer, Exception) else None
    if not isinstance(answer, Exception):
        route.mock(return_value=answer)
    assert switch.probe(V1, "key") is expected
    request = route.calls[0].request
    assert request.headers["x-api-key"] == "key"
    assert route.call_count == 1  # no retries


REFUSED = {
    "type": "about:blank",
    "title": "Unauthorized",
    "status": 401,
    "code": "invalid_api_key",
    "detail": "This API key is not valid. It may have been revoked or have expired.",
}


@pytest.mark.parametrize("code", ["invalid_api_key", "client_secret_not_api_key", "agent_trial_expired"])
@respx.mock
def test_a_key_v1_refuses_is_an_auth_error_not_v1_off(real_probe, code):
    route = respx.get(f"{V1}/me").mock(return_value=httpx.Response(401, json={**REFUSED, "code": code}))
    with pytest.raises(AuthError) as refused:
        switch.probe(V1, "bad-key")
    assert isinstance(refused.value, ProblemError) and refused.value.code == code
    assert refused.value.exit_code == 3 and "This API key is not valid" in str(refused.value)
    assert route.call_count == 1  # no retries


@respx.mock
def test_a_refused_key_is_never_cached_and_each_client_is_told(real_probe, tmp_path):
    route = respx.get(f"{V1}/me").mock(return_value=httpx.Response(401, json=REFUSED))
    for asked in (1, 2):
        with pytest.raises(AuthError):
            switch.Switch("bad-key", V1, switch.FileFlagCache(tmp_path)).on()
        assert route.call_count == asked
    assert switch.FileFlagCache(tmp_path).get(switch.cache_key(V1, "bad-key"), max_age=switch.KEEP_SECONDS) is None
    assert not (tmp_path / switch.CACHE_FILE).exists()


@respx.mock
def test_a_refused_key_is_an_auth_error_for_every_request_and_classic_is_never_asked(real_probe):
    respx.get(f"{V1}/me").mock(return_value=httpx.Response(401, json=REFUSED))
    # Classic's gateway answers a bad key 403 "Forbidden", which reads as a plain API error.
    classic = respx.get("https://app.tamarind.bio/api/jobs").mock(
        return_value=httpx.Response(403, json={"message": "Forbidden"})
    )
    with HTTPClient("https://app.tamarind.bio/api", "bad-key") as client:
        with pytest.raises(AuthError, match="This API key is not valid"):
            client.get_json("jobs")  # a request v1 answers when it is on
        with pytest.raises(AuthError, match="This API key is not valid") as refused:
            client.require_v1("Listing projects")  # an operation only v1 has
        assert not isinstance(refused.value, switch.V1NotEnabledError)
    assert classic.call_count == 0


@pytest.mark.parametrize(
    "answer",
    [httpx.Response(404, json={**REFUSED, "status": 404, "code": "not_found"}), httpx.Response(200, json={"clients": {"useV1": False}})],
)
@respx.mock
def test_a_good_key_with_v1_off_is_never_told_its_key_is_bad(real_probe, answer):
    respx.get(f"{V1}/me").mock(return_value=answer)
    classic = respx.get("https://app.tamarind.bio/api/jobs").mock(return_value=httpx.Response(200, json={"jobs": []}))
    with HTTPClient("https://app.tamarind.bio/api", "good-key") as client:
        assert client.get_json("jobs") == {"jobs": []}
        with pytest.raises(switch.V1NotEnabledError):
            client.require_v1("Listing projects")
    assert classic.call_count == 1


@respx.mock
def test_the_cli_exits_3_for_a_refused_key_and_auth_status_says_not_verified(real_probe, monkeypatch, tmp_path):
    for name in ("TAMARIND_API", "TAMARIND_API_BASE", "TAMARIND_V1_API_BASE", "TAMARIND_PROFILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("TAMARIND_API_KEY", "bad-key")
    respx.get(f"{V1}/me").mock(return_value=httpx.Response(401, json=REFUSED))
    classic = respx.get("https://app.tamarind.bio/api/jobs").mock(
        return_value=httpx.Response(403, json={"message": "Forbidden"})
    )
    runner = CliRunner()
    for args in (["projects", "list"], ["usage"], ["jobs", "get", "job_1"], ["jobs", "--limit", "1"], ["status", "nope"]):
        res = runner.invoke(app, ["--json", *args])
        assert isinstance(res.exception, AuthError) and res.exception.exit_code == 3, (args, res.output)
        assert "This API key is not valid" in str(res.exception)
    res = runner.invoke(app, ["--json", "auth", "status"])
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout) == {"profile": "default", "hasKey": True, "verified": False}
    res = runner.invoke(app, ["--json", "auth", "login", "--api-key", "bad-key"])
    assert isinstance(res.exception, AuthError) and "rejected by the API. Not saved." in str(res.exception)
    assert classic.call_count == 0
    assert runner.invoke(app, ["jobs", "--help"]).exit_code == 0  # help never asks


def test_asked_once_per_key_and_base_then_cached(monkeypatch):
    asked: list[tuple[str, str]] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append((base, key)), key == "on")[1])
    assert switch.Switch("on", V1).on() and switch.Switch("on", V1).on()
    assert not switch.Switch("off", V1).on()
    assert switch.Switch("on", "https://api-staging.tamarind.bio").on()
    assert asked == [(V1, "on"), (V1, "off"), ("https://api-staging.tamarind.bio", "on")]


def test_no_answer_routes_classic_for_the_client_and_is_never_cached(tmp_path, monkeypatch):
    answers = iter([None, True])
    asked: list[str] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append(key), next(answers))[1])
    one = switch.Switch("k", V1, switch.FileFlagCache(tmp_path))
    assert not one.on() and not one.on() and asked == ["k"]  # classic, kept for this client
    assert switch.FileFlagCache(tmp_path).get(switch.cache_key(V1, "k"), max_age=switch.KEEP_SECONDS) is None
    assert one.cached() is False and one.last_known() is False  # this client's own answer
    assert switch.Switch("k", V1, switch.FileFlagCache(tmp_path)).on()  # the next client asks again
    assert asked == ["k", "k"]


def test_a_v1_only_operation_asks_again_after_no_answer(monkeypatch):
    answers = iter([None, None, True])
    asked: list[str] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append(key), next(answers))[1])
    one = switch.Switch("k", V1)
    assert one.answered() is None and asked == ["k", "k"]  # still no answer
    assert one.answered() is True and asked == ["k", "k", "k"]
    assert one.answered() is True and asked == ["k", "k", "k"]  # kept once answered
    assert not one.on()  # what routes keeps the client's first answer: no API changes halfway


def test_a_v1_only_operation_trusts_a_real_no(monkeypatch):
    asked: list[str] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append(key), False)[1])
    one = switch.Switch("k", V1)
    assert one.answered() is False and one.answered() is False and asked == ["k"]


def test_no_key_no_base_or_the_escape_hatch_never_ask(monkeypatch):
    monkeypatch.setattr(switch, "probe", lambda *a, **k: pytest.fail("asked"))
    assert not switch.Switch(None, V1).on()
    assert not switch.Switch("k", None).on()
    monkeypatch.setenv("TAMARIND_API", "classic")
    assert not switch.Switch("k", V1).on()


def test_a_client_keeps_its_answer_and_new_clients_see_a_change_after_the_cache(monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(switch.time, "monotonic", lambda: clock[0])
    answers = iter([True, False])
    asked: list[str] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append(key), next(answers))[1])
    one = switch.Switch("k", V1)
    assert one.on()
    clock[0] += switch.CACHE_SECONDS - 1
    assert switch.Switch("k", V1).on() and asked == ["k"]  # a new client: the cache
    clock[0] += 2
    assert one.on() and asked == ["k"]  # a long wait keeps its API
    assert not switch.Switch("k", V1).on() and asked == ["k", "k"]  # a new client asks again


def test_an_unusable_cache_file_still_asks_once_per_process(tmp_path, monkeypatch):
    blocker = tmp_path / "file"
    blocker.write_text("")
    asked: list[str] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append(key), True)[1])
    # One CLI command builds several clients (the rest and catalog clients, a v1 client).
    for _ in range(3):
        one = switch.Switch("k", V1, switch.FileFlagCache(blocker))
        assert one.on() and one.on()
    assert asked == ["k"]


def test_an_answer_read_from_the_cache_is_kept_for_the_clients_life(tmp_path, monkeypatch):
    clock = [time_now := 1000.0]
    monkeypatch.setattr(switch.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(switch, "probe", lambda *a, **k: pytest.fail("asked"))
    switch.FileFlagCache(tmp_path).set(switch.cache_key(V1, "k"), True)
    one = switch.Switch("k", V1, switch.FileFlagCache(tmp_path))
    assert one.on()
    (tmp_path / switch.CACHE_FILE).unlink()
    clock[0] = time_now + switch.CACHE_SECONDS * 3
    assert one.on() and one.cached() is True


def test_the_file_cache_is_private_and_never_holds_the_key(tmp_path):
    cache = switch.FileFlagCache(tmp_path)
    key = switch.cache_key(V1, "secret-key-value")
    cache.set(key, True)
    text = cache.path.read_text()
    assert "secret-key-value" not in text and json.loads(text)[key]["useV1"] is True
    if os.name == "posix":
        assert stat.S_IMODE(cache.path.stat().st_mode) == 0o600
    assert switch.FileFlagCache(tmp_path).get(key) is True
    assert not list(tmp_path.glob(".v1-flag.json.*"))  # no temporary file left behind


def test_the_file_cache_keeps_old_answers_only_for_help(tmp_path, monkeypatch):
    cache = switch.FileFlagCache(tmp_path)
    cache.set("a", True)
    now = os.path.getmtime(cache.path)
    monkeypatch.setattr(switch.time, "time", lambda: now + switch.CACHE_SECONDS + 5)
    assert cache.get("a") is None
    assert cache.get("a", max_age=switch.KEEP_SECONDS) is True
    monkeypatch.setattr(switch.time, "time", lambda: now + switch.KEEP_SECONDS + 5)
    cache.set("b", False)  # writing drops what is past keeping
    assert set(json.loads(cache.path.read_text())) == {"b"}


@pytest.mark.parametrize("content", ["", "not json", "[1]", '{"k": "x"}', '{"k": {"useV1": "yes", "at": 1}}'])
def test_a_bad_cache_file_means_asking_again(tmp_path, content):
    (tmp_path / switch.CACHE_FILE).write_text(content)
    assert switch.FileFlagCache(tmp_path).get("k") is None


def test_an_unwritable_cache_is_ignored(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("")
    cache = switch.FileFlagCache(blocker)  # its "directory" is a file
    cache.set("k", True)
    assert cache.get("k") is None


# -- HTTPClient --------------------------------------------------------------------


def test_a_request_v1_has_no_form_for_never_asks(monkeypatch):
    monkeypatch.setattr(switch, "probe", lambda *a, **k: pytest.fail("asked"))
    monkeypatch.setattr(HTTPClient, "_classic_json", lambda self, method, path, **k: {"path": path})
    with HTTPClient("https://mcp.tamarind.bio", "k") as client:
        assert client.get_json("catalog/unknown") == {"path": "catalog/unknown"}
        assert client.get_json("catalog/tools/org/name/schema") == {"path": "catalog/tools/org/name/schema"}
        assert client.get_json("getPresignedUploadUrl") == {"path": "getPresignedUploadUrl"}


def test_no_answer_says_v1_could_not_be_reached_not_that_it_is_off(monkeypatch):
    answers = iter([None, None, False])
    monkeypatch.setattr(switch, "probe", lambda *a, **k: next(answers))
    with HTTPClient("https://app.tamarind.bio/api", "k") as client:
        with pytest.raises(switch.V1UnreachableError, match="didn't answer whether it's enabled") as raised:
            client.require_v1("Listing pipeline runs")
        assert not isinstance(raised.value, switch.V1NotEnabledError)
        assert "api.tamarind.bio didn't answer" in str(raised.value) and "Nothing was sent" in str(raised.value)
        with pytest.raises(switch.V1NotEnabledError, match="isn't enabled for this account"):
            client.require_v1("Listing pipeline runs")  # asked again: a real "no"


def test_no_answer_names_only_the_v1_host_never_credentials_in_its_base():
    said = str(switch.V1UnreachableError("Listing pipeline runs", "https://user:s3cret@api.example.test:8443/v1"))
    assert "api.example.test didn't answer" in said
    assert "s3cret" not in said and "user" not in said
    assert "the v1 API didn't answer" in str(switch.V1UnreachableError("Listing pipeline runs", None))


def test_without_a_key_classic_says_so_before_asking(monkeypatch):
    monkeypatch.setattr(switch, "probe", lambda *a, **k: pytest.fail("asked"))
    with HTTPClient("https://app.tamarind.bio/api", None) as client:
        with pytest.raises(AuthError, match="No API key configured"):
            client.get_json("jobs")
        with pytest.raises(AuthError, match="No API key configured"):
            client.v1()


def test_a_flag_cache_is_shared_through_its_file(tmp_path, monkeypatch):
    asked: list[str] = []
    monkeypatch.setattr(switch, "probe", lambda base, key, **k: (asked.append(key), True)[1])
    for _ in range(3):  # three CLI commands
        assert HTTPClient("https://app.tamarind.bio/api", "k", flag_cache=switch.FileFlagCache(tmp_path)).uses_v1()
    assert asked == ["k"]
    fresh = HTTPClient("https://app.tamarind.bio/api", "k", flag_cache=switch.FileFlagCache(tmp_path))
    assert fresh.cached_uses_v1() is True


@pytest.mark.skipif(os.name != "posix", reason="symlinks")
def test_a_cache_write_never_follows_a_planted_link(tmp_path, monkeypatch):
    class Fixed:
        hex = "planted"

    monkeypatch.setattr(switch.uuid, "uuid4", lambda: Fixed())
    victim = tmp_path / "victim.txt"
    victim.write_text("keep me")
    (tmp_path / f".{switch.CACHE_FILE}.planted").symlink_to(victim)
    cache = switch.FileFlagCache(tmp_path)
    cache.set("k", True)  # the planted name is refused: nothing written, nothing raised
    assert victim.read_text() == "keep me"
    assert cache.get("k") is None
    assert (tmp_path / f".{switch.CACHE_FILE}.planted").is_symlink()  # not ours to remove


def test_each_cache_write_uses_a_new_temporary_name(tmp_path, monkeypatch):
    names: list[str] = []
    real_open = os.open

    def recording_open(path, *args, **kwargs):  # type: ignore[no-untyped-def]
        names.append(os.path.basename(path))
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(switch.os, "open", recording_open)
    cache = switch.FileFlagCache(tmp_path)
    cache.set("a", True)
    cache.set("b", False)
    assert len(names) == 2 and names[0] != names[1]
    assert cache.get("a") is True and cache.get("b") is False


def test_v1_host_base_derives_its_own_v1_base_through_config(tmp_path, monkeypatch):
    from tamarind import config
    from tamarind._v1.switch import v1_base_for

    monkeypatch.setenv("TAMARIND_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("TAMARIND_V1_API_BASE", raising=False)
    cfg = config.load_config(api_base="https://api-staging.tamarind.bio")
    assert v1_base_for(cfg.api_base) == "https://api-staging.tamarind.bio"
