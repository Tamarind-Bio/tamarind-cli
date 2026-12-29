"""Unit tests for @tm.function, .deploy(), .remote(), and .map()."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

import tamarind as tm
from tamarind.custom_tools.resources import BuildAction, BuildResult
from tamarind.errors import NotFoundError, TamarindError


@tm.function(
    name="add-numbers",
    gpu="L4",
    memory="24Gi",
    cpu=4,
    packages=["numpy>=1.26"],
    allowed_hosts=["api.example.com"],
)
def add_numbers(a: int, b: int = 10) -> dict[str, int]:
    return {"sum": a + b}


def test_local_call_passthrough() -> None:
    assert add_numbers(2, 3) == {"sum": 5}
    assert add_numbers(5) == {"sum": 15}


def test_materialize_writes_valid_custom_tool_folder(tmp_path: Path) -> None:
    out = add_numbers.materialize(tmp_path / "bundle")
    assert (out / "Dockerfile").is_file()
    assert (out / "run.sh").is_file()
    assert (out / "_tm_runner.py").is_file()
    assert (out / "test_function_sdk.py").is_file()

    cfg = json.loads((out / "config.json").read_text(encoding="utf-8"))
    assert cfg["name"] == "add-numbers"
    assert cfg["gpuType"] == "L4"
    assert cfg["memory"] == "24Gi"
    assert cfg["cpu"] == 4
    assert cfg["network"] == {"allowedHosts": ["api.example.com"]}
    assert cfg["envVars"]["TAMARIND_FN_NAME"] == "add_numbers"
    assert cfg["inputs"][0]["name"] == "payload_json"

    dockerfile = (out / "Dockerfile").read_text(encoding="utf-8")
    assert "FROM python:3.12-slim" in dockerfile
    assert "numpy>=1.26" in dockerfile


def test_deploy_creates_tool_when_missing_and_publishes() -> None:
    mock_version = MagicMock()
    mock_version.version = "v1"
    mock_version.monitor.return_value = mock_version

    mock_tool = MagicMock()
    mock_tool.build.return_value = BuildResult(action=BuildAction.BUILD, version=mock_version)

    mock_sdk = MagicMock()
    mock_sdk.custom_tools.get.side_effect = NotFoundError("not found")
    mock_sdk.custom_tools.create.return_value = mock_tool

    ver = add_numbers.deploy(client=mock_sdk, wait=True, publish=True)
    assert ver is mock_version
    mock_sdk.custom_tools.create.assert_called_once()
    mock_tool.build.assert_called_once()
    mock_version.monitor.assert_called_once()
    mock_version.publish.assert_called_once()
    assert add_numbers._deployed_version == "v1"


def test_remote_submits_waits_and_deserializes_result() -> None:
    mock_sdk = MagicMock()
    add_numbers._deployed_version = "v1"

    with (
        patch("tamarind._function.rest.submit_job") as m_submit,
        patch(
            "tamarind._function.jobs_helpers.wait_for_job",
            return_value={"JobStatus": "Complete"},
        ) as m_wait,
        patch(
            "tamarind._function._download_result_json",
            return_value={"sum": 42},
        ) as m_dl,
    ):
        res = add_numbers.remote(30, b=12, _client=mock_sdk, _job_name="add-job-1")

    assert res == {"sum": 42}
    m_submit.assert_called_once()
    _, kwargs = m_submit.call_args
    assert kwargs["job_name"] == "add-job-1"
    assert kwargs["job_type"] == "add-numbers"
    assert json.loads(kwargs["settings"]["payload_json"]) == {"args": [], "kwargs": {"a": 30, "b": 12}}
    assert m_wait.call_args.kwargs["name"] == "add-job-1"
    m_dl.assert_called_once_with(mock_sdk, "add-job-1")


def test_map_uses_single_submit_batch_and_preserves_order() -> None:
    mock_sdk = MagicMock()
    add_numbers._deployed_version = "v1"

    # Simulate async batch ingestion: first poll returns empty, second returns all 3 complete (out of order).
    batch_polls = [
        {"jobs": []},
        {
            "jobs": [
                {"JobName": "add-batch-0002", "JobStatus": "Complete"},
                {"JobName": "add-batch-0000", "JobStatus": "Complete"},
                {"JobName": "add-batch-0001", "JobStatus": "Complete"},
            ]
        },
    ]

    with (
        patch("tamarind._function.rest.submit_batch") as m_batch,
        patch("tamarind._function.rest.get_jobs", side_effect=batch_polls),
        patch(
            "tamarind._function._download_result_json",
            side_effect=[{"sum": 11}, {"sum": 7}, {"sum": 25}],
        ),
    ):
        results = add_numbers.map(
            [1, (3, 4), {"a": 10, "b": 15}],
            client=mock_sdk,
            batch_name="add-batch",
            poll_interval=0.0,
        )

    assert results == [{"sum": 11}, {"sum": 7}, {"sum": 25}]
    m_batch.assert_called_once()
    _, kwargs = m_batch.call_args
    assert kwargs["batch_name"] == "add-batch"
    assert kwargs["job_type"] == "add-numbers"
    assert kwargs["job_names"] == ["add-batch-0000", "add-batch-0001", "add-batch-0002"]
    decoded = [json.loads(s["payload_json"])["kwargs"] for s in kwargs["settings"]]
    assert decoded == [{"a": 1, "b": 10}, {"a": 3, "b": 4}, {"a": 10, "b": 15}]


def test_map_return_exceptions() -> None:
    mock_sdk = MagicMock()
    add_numbers._deployed_version = "v1"

    with (
        patch("tamarind._function.rest.submit_batch"),
        patch(
            "tamarind._function.rest.get_jobs",
            return_value={
                "jobs": [
                    {"JobName": "err-batch-0000", "JobStatus": "Complete"},
                    {"JobName": "err-batch-0001", "JobStatus": "Failed"},
                ]
            },
        ),
        patch("tamarind._function._download_result_json", return_value={"sum": 11}),
    ):
        results = add_numbers.map(
            [1, 2],
            client=mock_sdk,
            batch_name="err-batch",
            poll_interval=0.0,
            return_exceptions=True,
        )

    assert results[0] == {"sum": 11}
    assert isinstance(results[1], TamarindError)


def test_tm_image_builder_compiles_deterministic_dockerfile(tmp_path: Path) -> None:
    pkg_dir = tmp_path / "my_lib"
    pkg_dir.mkdir()
    (pkg_dir / "__init__.py").write_text("VAL = 1\n")

    img = (
        tm.Image.pytorch("2.14.1-cuda12.6-cudnn9-runtime")
        .apt_install("g++", "git")
        .pip_install("peft>=0.14.0", "gemmi>=0.6.5")
        .run_commands("echo ok")
        .env({"HF_HUB_OFFLINE": "1"})
        .add_local_dir(pkg_dir)
    )
    df = img.to_dockerfile()
    assert "FROM pytorch/pytorch:2.14.1-cuda12.6-cudnn9-runtime" in df
    assert 'ENV PIP_BREAK_SYSTEM_PACKAGES="1"' in df
    assert 'ENV HF_HUB_OFFLINE="1"' in df
    assert "apt-get install -y --no-install-recommends g++ git" in df
    assert 'pip install --no-cache-dir "peft>=0.14.0" "gemmi>=0.6.5"' in df
    assert "RUN echo ok" in df

    @tm.function(name="img-fn", image=img, gpu="L4")
    def fn_with_img(x: int) -> int:
        return x * 2

    bundle = fn_with_img.materialize(tmp_path / "out")
    assert (bundle / "Dockerfile").read_text(encoding="utf-8") == df
    assert (bundle / "my_lib" / "__init__.py").is_file()
