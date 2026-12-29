"""``tamarind training`` — Training Pipelines and Runs CLI."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Optional

import typer

from ...errors import TamarindError, ValidationError
from .. import output

app = typer.Typer(no_args_is_help=True, help="Manage Training Pipelines and Training Runs.")
pipelines_app = typer.Typer(no_args_is_help=True, help="Create, update, and inspect Training Pipelines.")
runs_app = typer.Typer(no_args_is_help=True, help="Start, inspect, and monitor Training Runs.")

app.add_typer(pipelines_app, name="pipelines")
app.add_typer(runs_app, name="runs")

_TERMINAL_RUN_STATUSES = frozenset({"succeeded", "failed", "gated", "cancelled", "canceled"})


def _parse_kv(items: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for raw in items:
        if "=" not in raw:
            raise ValidationError(f"Expected KEY=VALUE for --param, got {raw!r}")
        k, v = raw.split("=", 1)
        k = k.strip()
        if not k:
            raise ValidationError(f"Empty parameter key in {raw!r}")
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            out[k] = v
    return out


def _poll_run(client: Any, run_id: str, *, poll_interval: float, quiet: bool, as_json: bool) -> dict[str, Any]:
    while True:
        run = client.get_json(f"training/runs/{run_id}")
        if not isinstance(run, dict):
            raise TamarindError(f"Unexpected response for training run {run_id!r}")
        status = str(run.get("status") or "")
        if not quiet and not as_json:
            stages = ", ".join(
                f"{s.get('stageKey')}={s.get('status')}" for s in (run.get("stages") or [])
            )
            typer.echo(f"{run_id} | status={status} | stages: [{stages}]", err=True)
        if status.lower() in _TERMINAL_RUN_STATUSES:
            return run
        time.sleep(poll_interval)


@pipelines_app.command("list")
def list_pipelines(ctx: typer.Context) -> None:
    """List Training Pipelines visible to your account."""
    state = ctx.obj
    with state.v1_rest_client() as client:
        resp = client.get_json("training/pipelines")
    items = resp.get("items", []) if isinstance(resp, dict) else []
    rows = [
        {
            "id": p.get("id", ""),
            "name": p.get("name", ""),
            "latestVersion": p.get("latestVersion", ""),
            "publishedVersion": p.get("publishedVersion", ""),
            "ownerEmail": p.get("ownerEmail", ""),
        }
        for p in items
    ]
    human = output.render_table(rows, ["id", "name", "latestVersion", "publishedVersion", "ownerEmail"])
    output.emit(resp, state.output, human=human)


@pipelines_app.command("get")
def get_pipeline(
    ctx: typer.Context,
    pipeline_id: str = typer.Argument(..., help="Training Pipeline UUID."),
) -> None:
    """Fetch a Training Pipeline definition by ID."""
    state = ctx.obj
    with state.v1_rest_client() as client:
        resp = client.get_json(f"training/pipelines/{pipeline_id}")
    output.emit(resp, state.output, human=json.dumps(resp, indent=2))


@pipelines_app.command("create")
def create_pipeline(
    ctx: typer.Context,
    definition: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True),
) -> None:
    """Create a new Training Pipeline from a JSON definition file."""
    state = ctx.obj
    try:
        payload = json.loads(definition.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"Could not parse pipeline JSON {definition}: {exc}") from exc
    with state.v1_rest_client() as client:
        resp = client.post_json("training/pipelines", json_body=payload)
    human = f"created pipeline {resp.get('id')} ({resp.get('name')}, v{resp.get('latestVersion', 1)})"
    output.emit(resp, state.output, human=human)


@pipelines_app.command("update")
def update_pipeline(
    ctx: typer.Context,
    pipeline_id: str = typer.Argument(..., help="Existing Training Pipeline UUID."),
    definition: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True),
) -> None:
    """Publish a new version of an existing Training Pipeline from a JSON file."""
    state = ctx.obj
    try:
        payload = json.loads(definition.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"Could not parse pipeline JSON {definition}: {exc}") from exc
    with state.v1_rest_client() as client:
        resp = client.post_json(f"training/pipelines/{pipeline_id}/versions", json_body=payload)
    ver = resp.get("version") or resp.get("latestVersion")
    output.emit(resp, state.output, human=f"updated pipeline {pipeline_id} -> v{ver}")


@runs_app.command("list")
def list_runs(ctx: typer.Context) -> None:
    """List Training Runs visible to your account."""
    state = ctx.obj
    with state.v1_rest_client() as client:
        resp = client.get_json("training/runs")
    items = resp.get("items", []) if isinstance(resp, dict) else []
    rows = [
        {
            "id": r.get("id", ""),
            "pipelineId": r.get("pipelineId", ""),
            "version": r.get("version", ""),
            "status": r.get("status", ""),
            "createdAt": r.get("createdAt", ""),
        }
        for r in items
    ]
    human = output.render_table(rows, ["id", "pipelineId", "version", "status", "createdAt"])
    output.emit(resp, state.output, human=human)


@runs_app.command("get")
def get_run(
    ctx: typer.Context,
    run_id: str = typer.Argument(..., help="Training Run UUID."),
) -> None:
    """Inspect a Training Run's status, stages, gates, and registered models."""
    state = ctx.obj
    with state.v1_rest_client() as client:
        resp = client.get_json(f"training/runs/{run_id}")
    output.emit(resp, state.output, human=json.dumps(resp, indent=2))


@runs_app.command("create")
def create_run(
    ctx: typer.Context,
    pipeline_id: str = typer.Argument(..., help="Training Pipeline UUID."),
    version: Optional[int] = typer.Option(None, "--version", min=1, help="Pipeline version number."),
    param: Optional[list[str]] = typer.Option(
        None, "--param", "-p", help="Repeatable KEY=VALUE parameter (values parsed as JSON when valid)."
    ),
    params_file: Optional[Path] = typer.Option(
        None, "--params-file", exists=True, dir_okay=False, readable=True, help="JSON object of run parameters."
    ),
    wait: bool = typer.Option(False, "--wait", help="Poll until the run finishes."),
    poll_interval: float = typer.Option(10.0, "--poll-interval", min=0.1),
) -> None:
    """Start a new Training Run (and optionally wait for completion)."""
    state = ctx.obj
    parameters: dict[str, Any] = {}
    if params_file is not None:
        try:
            loaded = json.loads(params_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValidationError(f"Could not parse --params-file: {exc}") from exc
        if not isinstance(loaded, dict):
            raise ValidationError("--params-file must contain a JSON object.")
        parameters.update(loaded)
    if param:
        parameters.update(_parse_kv(param))

    payload: dict[str, Any] = {"pipelineId": pipeline_id, "parameters": parameters}
    if version is not None:
        payload["version"] = version

    with state.v1_rest_client() as client:
        resp = client.post_json("training/runs", json_body=payload)
        if wait and isinstance(resp, dict) and resp.get("id"):
            resp = _poll_run(
                client,
                str(resp["id"]),
                poll_interval=poll_interval,
                quiet=state.output.quiet,
                as_json=state.output.json,
            )
    output.emit(
        resp,
        state.output,
        human=f"run {resp.get('id')} | status={resp.get('status')} | jobId={resp.get('jobId')}",
    )


@runs_app.command("wait")
def wait_run(
    ctx: typer.Context,
    run_id: str = typer.Argument(..., help="Training Run UUID."),
    poll_interval: float = typer.Option(10.0, "--poll-interval", min=0.1),
) -> None:
    """Poll a Training Run until it reaches a terminal status."""
    state = ctx.obj
    with state.v1_rest_client() as client:
        resp = _poll_run(
            client,
            run_id,
            poll_interval=poll_interval,
            quiet=state.output.quiet,
            as_json=state.output.json,
        )
    output.emit(
        resp,
        state.output,
        human=f"run {resp.get('id')} | status={resp.get('status')} | error={resp.get('error')}",
    )
