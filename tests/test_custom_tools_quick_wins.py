"""Unit tests for local custom-tools config validation, HF air-gap warning, and logs --follow."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from tamarind.cli.main import app
from tamarind.custom_tools.resources import BuildEvent, BuildLogPage
from tamarind.custom_tools.transport import PublicVersionStatus
from tamarind.custom_tools.validation import validate_folder


def _make_tool_folder(
    tmp_path: Path,
    *,
    main_py: str = "print('ok')\n",
    run_sh: str = "#!/bin/bash\npython3 main.py\n",
    config: dict | None = None,
) -> Path:
    d = tmp_path / "my-tool"
    d.mkdir(parents=True, exist_ok=True)
    (d / "Dockerfile").write_text("FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\n")
    (d / "run.sh").write_text(run_sh)
    (d / "main.py").write_text(main_py)
    (d / "config.json").write_text(
        json.dumps(config or {"name": "my-tool", "gpuType": "None", "memory": "12Gi"})
    )
    return d


def test_hf_from_pretrained_warning_in_air_gapped_tool(tmp_path: Path) -> None:
    folder = _make_tool_folder(
        tmp_path,
        main_py="from transformers import AutoModel\nm = AutoModel.from_pretrained('/opt/models/base')\n",
    )
    report = validate_folder(folder)
    assert report.valid
    assert any(w.code == "runtime_hf_hub_access" and w.path == "main.py" for w in report.warnings)


def test_hf_warning_suppressed_with_offline_env_or_local_files_only(tmp_path: Path) -> None:
    f1 = _make_tool_folder(
        tmp_path / "a",
        main_py="m = AutoModel.from_pretrained('/opt/models/base', local_files_only=True)\n",
    )
    assert not any(w.code == "runtime_hf_hub_access" for w in validate_folder(f1).warnings)

    f2 = _make_tool_folder(
        tmp_path / "b",
        main_py="m = AutoModel.from_pretrained('/opt/models/base')\n",
        run_sh="#!/bin/bash\nexport HF_HUB_OFFLINE=1\npython3 main.py\n",
    )
    assert not any(w.code == "runtime_hf_hub_access" for w in validate_folder(f2).warnings)


def test_local_validate_catches_invalid_memory_gpu_count_disk_and_file_ext(tmp_path: Path) -> None:
    folder = _make_tool_folder(
        tmp_path,
        config={
            "name": "my-tool",
            "gpuType": "L4",
            "memory": "20Gi",
            "gpuCount": 4,
            "diskGi": 250,
            "inputs": [{"name": "data", "type": "file", "extension": [".CSV"]}],
        },
    )
    report = validate_folder(folder)
    assert not report.valid
    codes = {e.code for e in report.errors}
    assert "invalid_memory" in codes
    assert "invalid_gpu_count" in codes
    assert "invalid_disk_gi" in codes
    assert "invalid_file_extension" in codes


def test_local_validate_accepts_valid_multi_gpu_config(tmp_path: Path) -> None:
    folder = _make_tool_folder(
        tmp_path,
        config={
            "name": "my-tool",
            "gpuType": "H100",
            "gpuCount": 4,
            "memory": "512Gi",
            "cpu": 64,
            "diskGi": 200,
            "inputs": [{"name": "data", "type": "file", "extension": ["tar", "jsonl"]}],
        },
    )
    report = validate_folder(folder)
    assert report.valid, report.errors


def test_custom_tools_logs_follow_streams_until_terminal() -> None:
    page1 = BuildLogPage(
        items=(BuildEvent(timestamp=1, message="step 1"),),
        status=PublicVersionStatus.RUNNING,
        next_cursor="c1",
        error=None,
    )
    page2 = BuildLogPage(
        items=(BuildEvent(timestamp=2, message="step 2"),),
        status=PublicVersionStatus.COMPLETE,
        next_cursor="c2",
        error=None,
    )
    page3 = BuildLogPage(
        items=(),
        status=PublicVersionStatus.COMPLETE,
        next_cursor="c2",
        error=None,
    )
    mock_ver = MagicMock()
    mock_ver.logs.side_effect = [page1, page2, page3]
    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.custom_tools.get.return_value.get_version.return_value = mock_ver

    runner = CliRunner()
    with patch("tamarind.cli.main.State.sdk_client", return_value=mock_client):
        res = runner.invoke(
            app,
            ["--json", "custom-tools", "logs", "my-tool", "v1", "--follow", "--poll-interval", "0.05"],
        )
    assert res.exit_code == 0, res.stdout + res.stderr
    payload = json.loads(res.stdout)
    assert [i["message"] for i in payload["items"]] == ["step 1", "step 2"]
    assert payload["status"] == "Complete"
