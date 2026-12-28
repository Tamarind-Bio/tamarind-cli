"""Unit tests for custom-tools build --include/--publish, jobs logs --follow, and tamarind training CLI."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from tamarind.cli.main import app
from tamarind.custom_tools.resources import BuildAction, BuildResult, Version
from tamarind.custom_tools.transport import PublicVersionStatus


def test_custom_tools_build_include_and_publish(tmp_path: Path) -> None:
    tool_dir = tmp_path / "stage_sft"
    tool_dir.mkdir()
    (tool_dir / "Dockerfile").write_text("FROM python:3.12-slim\n")
    (tool_dir / "run.sh").write_text("#!/bin/bash\npython3 main.py\n")
    (tool_dir / "config.json").write_text(json.dumps({"name": "my-tool", "gpuType": "None"}))

    shared_pkg = tmp_path / "shared_pkg"
    shared_pkg.mkdir()
    (shared_pkg / "__init__.py").write_text("X = 1\n")

    captured_files: list[str] = []

    mock_version = MagicMock(spec=Version)
    mock_version.version = "v2"
    mock_version.tool_name = "my-tool"
    mock_version.status = PublicVersionStatus.COMPLETE
    mock_version.terminal = True
    mock_version.created_at = "2026-12-27T00:00:00Z"
    mock_version.started_at = "2026-12-27T00:00:01Z"
    mock_version.completed_at = "2026-12-27T00:00:10Z"
    mock_version.finished_at = "2026-12-27T00:00:10Z"
    mock_version.source_revision = "rev1"
    mock_version.source_digest = "sha256:abc"
    mock_version.origin = "save"
    mock_version.error = None
    mock_version.monitor.return_value = mock_version

    def _fake_build(build_dir: Path, *, idempotency_key=None):
        for p in sorted(build_dir.rglob("*")):
            if p.is_file():
                captured_files.append(str(p.relative_to(build_dir)))
        return BuildResult(action=BuildAction.REUSE_IMAGE, version=mock_version)

    mock_tool = MagicMock()
    mock_tool.build.side_effect = _fake_build
    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.custom_tools.get.return_value = mock_tool

    runner = CliRunner()
    with patch("tamarind.cli.main.State.sdk_client", return_value=mock_client):
        res = runner.invoke(
            app,
            [
                "--json",
                "custom-tools",
                "build",
                "my-tool",
                str(tool_dir),
                "--include",
                str(shared_pkg),
                "--publish",
            ],
        )
    assert res.exit_code == 0, res.stdout + res.stderr
    assert "shared_pkg/__init__.py" in captured_files
    mock_version.publish.assert_called_once()
    payload = json.loads(res.stdout)
    assert payload["action"] == "reuse_image"
    assert payload["published"] is True


def test_training_pipelines_list_and_run_create(tmp_path: Path) -> None:
    mock_rest = MagicMock()
    mock_rest.__enter__.return_value = mock_rest
    mock_rest.get_json.return_value = {
        "items": [
            {
                "id": "pipe-1",
                "name": "llm-sp",
                "latestVersion": 2,
                "publishedVersion": 2,
                "ownerEmail": "a@b.com",
            }
        ]
    }
    mock_rest.post_json.return_value = {
        "id": "run-1",
        "pipelineId": "pipe-1",
        "status": "queued",
        "jobId": "job_123",
    }

    runner = CliRunner()
    with patch("tamarind.cli.main.State.v1_rest_client", return_value=mock_rest):
        r1 = runner.invoke(app, ["--json", "training", "pipelines", "list"])
        assert r1.exit_code == 0, r1.stdout + r1.stderr
        assert json.loads(r1.stdout)["items"][0]["id"] == "pipe-1"

        r2 = runner.invoke(
            app,
            [
                "--json",
                "training",
                "runs",
                "create",
                "pipe-1",
                "--version",
                "2",
                "-p",
                "sft_steps=4",
                "-p",
                "representation=python_dsl",
            ],
        )
        assert r2.exit_code == 0, r2.stdout + r2.stderr
        assert json.loads(r2.stdout)["id"] == "run-1"
        _, kwargs = mock_rest.post_json.call_args
        assert kwargs["json_body"] == {
            "pipelineId": "pipe-1",
            "version": 2,
            "parameters": {"sft_steps": 4, "representation": "python_dsl"},
        }


def test_jobs_logs_follow_streams_until_complete() -> None:
    mock_cat = MagicMock()
    mock_cat.__enter__.return_value = mock_cat
    mock_cat.get_json.side_effect = [
        {"log": "line 1\n"},
        {"log": "line 1\nline 2\n"},
    ]
    mock_rest = MagicMock()
    mock_rest.__enter__.return_value = mock_rest

    runner = CliRunner()
    with (
        patch("tamarind.cli.main.State.catalog_client", return_value=mock_cat),
        patch("tamarind.cli.main.State.rest_client", return_value=mock_rest),
        patch(
            "tamarind.cli.commands.jobs.rest.get_jobs",
            side_effect=[{"JobStatus": "Running"}, {"JobStatus": "Complete"}],
        ),
    ):
        res = runner.invoke(
            app, ["--json", "logs", "my-job", "--follow", "--poll-interval", "0.1"]
        )
    assert res.exit_code == 0, res.stdout + res.stderr
    assert json.loads(res.stdout)["log"] == "line 1\nline 2\n"
