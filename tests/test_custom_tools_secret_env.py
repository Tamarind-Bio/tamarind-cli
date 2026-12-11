"""``tamarind custom-tools secret``: write-only values, never on the command line or in any output."""

from __future__ import annotations

import json
import os
from types import SimpleNamespace

import httpx
import pytest
import respx
from typer.testing import CliRunner

from tamarind import Tamarind
from tamarind.cli.main import State, app
from tamarind.custom_tools.validation import unset_secret_env_problems, validate_folder
from test_custom_tools_sdk import BASE, _tool

runner = CliRunner()
ENV = {"TAMARIND_API_KEY": "test-key", "TAMARIND_API_BASE": "https://api.test/"}
VALUE = "sk-value-never-shown"


@respx.mock
def test_sdk_sends_values_and_reads_back_only_names() -> None:
    respx.get(f"{BASE}custom-tools/example").mock(return_value=httpx.Response(200, json=_tool()))
    listed = respx.get(f"{BASE}custom-tools/example/secret-env").mock(
        return_value=httpx.Response(200, json={"names": ["API_KEY"]})
    )
    bulk = respx.put(f"{BASE}custom-tools/example/secret-env").mock(
        return_value=httpx.Response(200, json={"names": ["API_KEY", "HF_TOKEN"]})
    )
    cleared = respx.delete(f"{BASE}custom-tools/example/secret-env/API_KEY").mock(
        return_value=httpx.Response(200, json={"names": ["HF_TOKEN"]})
    )

    with Tamarind(api_key="key", api_base=BASE) as client:
        tool = client.custom_tools.get("example")
        assert tool.secret_env_names() == ("API_KEY",)
        assert tool.set_secret_env({"API_KEY": VALUE, "OLD": None}) == ("API_KEY", "HF_TOKEN")
        assert tool.clear_secret_env("API_KEY") == ("HF_TOKEN",)

    assert listed.called
    assert json.loads(bulk.calls.last.request.content) == {
        "values": {"API_KEY": VALUE, "OLD": None}
    }
    assert cleared.called


class _Tool:
    def __init__(self) -> None:
        self.saved: dict[str, str | None] = {}
        self.names: tuple[str, ...] = ("API_KEY",)

    def secret_env_names(self):
        return self.names

    def set_secret_env(self, values):
        self.saved = dict(values)
        return tuple(sorted(set(self.names) | {k for k, v in values.items() if v is not None}))

    def clear_secret_env(self, name):
        self.cleared = name
        return tuple(n for n in self.names if n != name)


def _install(monkeypatch) -> _Tool:
    tool = _Tool()
    sdk = SimpleNamespace(custom_tools=SimpleNamespace(get=lambda name: tool))

    class _Ctx:
        def __enter__(self):
            return sdk

        def __exit__(self, *exc):
            return None

    monkeypatch.setattr(State, "sdk_client", lambda _state: _Ctx())
    return tool


def test_set_reads_the_value_from_stdin_and_never_prints_it(monkeypatch) -> None:
    tool = _install(monkeypatch)
    result = runner.invoke(
        app,
        ["--json", "custom-tools", "secret", "set", "fold", "HF_TOKEN"],
        input=VALUE + "\n",
        env=ENV,
    )
    assert result.exit_code == 0, result.output
    assert tool.saved == {"HF_TOKEN": VALUE}
    assert VALUE not in result.output
    assert json.loads(result.stdout) == {"name": "fold", "names": ["API_KEY", "HF_TOKEN"]}


def test_set_reads_a_file_and_an_env_file_in_one_write(monkeypatch, tmp_path) -> None:
    tool = _install(monkeypatch)
    key = tmp_path / "key.txt"
    key.write_text(VALUE + "\n")
    result = runner.invoke(
        app, ["custom-tools", "secret", "set", "fold", "HF_TOKEN", "--file", str(key)], env=ENV
    )
    assert result.exit_code == 0, result.output
    assert tool.saved == {"HF_TOKEN": VALUE}

    env = tmp_path / ".env.secrets"
    env.write_text(f"# keys\nexport A_KEY={VALUE}\nB_KEY='{VALUE}2'\n\n")
    result = runner.invoke(
        app, ["custom-tools", "secret", "set", "fold", "--env-file", str(env)], env=ENV
    )
    assert result.exit_code == 0, result.output
    assert tool.saved == {"A_KEY": VALUE, "B_KEY": VALUE + "2"}
    assert VALUE not in result.output


def test_set_refuses_a_bad_name_or_an_empty_value(monkeypatch, tmp_path) -> None:
    tool = _install(monkeypatch)
    bad = runner.invoke(app, ["custom-tools", "secret", "set", "fold", "lower"], input="v", env=ENV)
    empty = runner.invoke(
        app, ["custom-tools", "secret", "set", "fold", "KEY"], input="\n", env=ENV
    )
    env = tmp_path / "bad.env"
    env.write_text(f"not a line {VALUE}\n")
    malformed = runner.invoke(
        app, ["custom-tools", "secret", "set", "fold", "--env-file", str(env)], env=ENV
    )
    assert bad.exit_code != 0 and empty.exit_code != 0 and malformed.exit_code != 0
    assert VALUE not in malformed.output
    assert tool.saved == {}


def test_clear_asks_first_and_list_shows_names(monkeypatch) -> None:
    tool = _install(monkeypatch)
    refused = runner.invoke(
        app, ["--json", "custom-tools", "secret", "clear", "fold", "API_KEY"], env=ENV
    )
    allowed = runner.invoke(
        app, ["--json", "custom-tools", "secret", "clear", "fold", "API_KEY", "--yes"], env=ENV
    )
    listed = runner.invoke(app, ["--json", "custom-tools", "secret", "list", "fold"], env=ENV)
    assert refused.exit_code == 2
    assert allowed.exit_code == 0 and tool.cleared == "API_KEY"
    assert json.loads(listed.stdout) == {"name": "fold", "names": ["API_KEY"]}


def _source(tmp_path, config: dict) -> None:
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n")
    (tmp_path / "run.sh").write_text("#!/bin/sh\ncurl -s https://api.openai.com/v1/models\n")
    (tmp_path / "config.json").write_text(json.dumps(config))


def test_listed_hosts_silence_the_network_warning(tmp_path) -> None:
    _source(tmp_path, {})
    assert [w.code for w in validate_folder(tmp_path).warnings] == ["runtime_network_access"]
    _source(tmp_path, {"network": {"allowedHosts": ["api.openai.com"]}})
    assert validate_folder(tmp_path).warnings == ()


def test_validate_with_a_tool_names_unset_secrets(monkeypatch, tmp_path) -> None:
    _install(monkeypatch)
    _source(
        tmp_path, {"secretEnvVars": ["API_KEY", "HF_TOKEN"], "network": {"allowedHosts": ["x.org"]}}
    )
    result = runner.invoke(
        app, ["--json", "custom-tools", "validate", str(tmp_path), "--tool", "fold"], env=ENV
    )
    assert result.exit_code == 0, result.output
    warnings = json.loads(result.stdout)["warnings"]
    assert [(w["code"], w["message"].split()[0]) for w in warnings] == [
        ("secret_env_unset", "HF_TOKEN")
    ]
    assert unset_secret_env_problems(("A",), ("A",)) == ()


def test_secret_names_come_from_the_checked_snapshot_only(tmp_path) -> None:
    _source(tmp_path, {"secretEnvVars": ["API_KEY", 3]})
    assert validate_folder(tmp_path).secret_env_vars == ("API_KEY",)


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="needs POSIX FIFOs")
def test_a_rejected_config_is_never_reopened(tmp_path) -> None:
    _source(tmp_path, {"secretEnvVars": ["API_KEY"]})
    # A FIFO config.json fails the source checks; reading it again would block.
    (tmp_path / "config.json").unlink()
    os.mkfifo(tmp_path / "config.json")
    result = runner.invoke(app, ["--json", "custom-tools", "validate", str(tmp_path)], env=ENV)
    assert result.exit_code != 0
    assert json.loads(result.stdout)["errors"][0]["code"] == "invalid_source_tree"


def test_a_prompt_that_would_echo_is_refused(monkeypatch) -> None:
    import getpass
    import warnings

    from tamarind.cli import output
    from tamarind.cli.commands import custom_tools as commands

    def echoing(prompt: str = "") -> str:
        warnings.warn("Can not control echo on the terminal.", getpass.GetPassWarning, stacklevel=2)
        return VALUE

    monkeypatch.setattr(output, "is_stdin_tty", lambda: True)
    monkeypatch.setattr(getpass, "getpass", echoing)
    with pytest.raises(Exception) as refused:
        commands._read_value(None)
    assert "--file" in str(refused.value)
    assert VALUE not in str(refused.value)
