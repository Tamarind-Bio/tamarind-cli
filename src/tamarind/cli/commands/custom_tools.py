"""``tamarind custom-tools`` — organization Custom Tool lifecycle commands."""

from __future__ import annotations

from dataclasses import asdict
import getpass
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
from typing import Any, Optional
import warnings

import typer

from ...custom_tools.resources import BuildEvent, CustomTool, Version
from ...custom_tools.transport import (
    GpuType,
    MemorySize,
    PublicCustomToolStatus,
    PublicVersionStatus,
)
from ...custom_tools.validation import (
    ValidationProblem,
    ValidationReport,
    unset_secret_env_problems,
    validate_folder,
)
from ...errors import ExitCode, TamarindError, ValidationError
from ..inputs import effective_job_name, effective_job_type, resolve_job_input
from .. import output
from ..v1.generic import ContractGroup


app = typer.Typer(no_args_is_help=True, cls=ContractGroup)


def _value(value: object) -> object:
    return getattr(value, "value", value)


def _problem(problem: ValidationProblem) -> dict[str, str]:
    return {
        "code": problem.code,
        "path": problem.path,
        "message": problem.message,
    }


def _report(report: ValidationReport) -> dict[str, object]:
    return {
        "valid": report.valid,
        "errors": [_problem(item) for item in report.errors],
        "warnings": [_problem(item) for item in report.warnings],
    }


def _tool(tool: CustomTool) -> dict[str, object]:
    return {
        "name": tool.name,
        "displayName": tool.display_name,
        "description": tool.description,
        "functions": list(tool.functions),
        "status": _value(tool.status),
        "gpuType": _value(tool.gpu_type),
        "memory": _value(tool.memory),
        "cpu": tool.cpu,
        "homeDiskGi": tool.home_disk_gi,
        "maxRuntimeSeconds": tool.max_runtime_seconds,
        "hasSource": tool.has_source,
        "sourceDigest": tool.source_digest,
        "published": tool.published,
        "autoPublish": tool.auto_publish,
        "estTime": tool.est_time,
        "paperUrl": tool.paper_url,
        "tags": list(tool.tags),
        "defaultVersion": tool.default_version,
        "createdAt": tool.created_at,
        "updatedAt": tool.updated_at,
        "canEdit": tool.can_edit,
        "canBuild": tool.can_build,
    }


def _version(version: Version) -> dict[str, object]:
    error = None
    if version.error is not None:
        error = {"code": version.error.code, "message": version.error.message}
    return {
        "version": version.version,
        "toolName": version.tool_name,
        "sourceRevision": version.source_revision,
        "sourceDigest": version.source_digest,
        "status": _value(version.status),
        "terminal": version.terminal,
        "origin": version.origin,
        "createdAt": version.created_at,
        "startedAt": version.started_at,
        "completedAt": version.completed_at,
        "error": error,
    }


def _tool_human(tool: CustomTool) -> str:
    published = "published" if tool.published else "unpublished"
    return (
        f"{tool.display_name or tool.name}  [{tool.name}]\n"
        f"status: {tool.status}  {published}\n"
        f"default version: {tool.default_version or '(none)'}\n"
        f"resources: {tool.cpu} CPU, {tool.memory}, GPU {tool.gpu_type}"
    )


def _version_human(version: Version) -> str:
    error = f"\nerror: {version.error.message}" if version.error is not None else ""
    return (
        f"{version.tool_name}/{version.version}\n"
        f"status: {version.status}\n"
        f"terminal: {'yes' if version.terminal else 'no'}{error}"
    )


def _event_printer(mode: output.OutputMode):
    if mode.json:
        return None

    def show(event: BuildEvent) -> None:
        output.info(event.message, mode)

    return show


def _get_version(client: Any, tool_name: str, version_number: str) -> Version:
    return client.custom_tools.get(tool_name).get_version(version_number)


def _attach_version_context(
    exc: TamarindError, *, version: Version, action: object | None = None
) -> TamarindError:
    """Keep the durable reattachment handle when a local wait fails."""
    detail = dict(exc.detail) if isinstance(exc.detail, dict) else {}
    if exc.detail is not None and not isinstance(exc.detail, dict):
        detail["upstreamDetail"] = exc.detail
    detail.update(
        {
            "toolName": version.tool_name,
            "version": version.version,
        }
    )
    if action is not None:
        detail["action"] = _value(action)
    exc.detail = detail
    return exc


@app.command("list")
def list_tools(
    ctx: typer.Context,
    status: Optional[PublicCustomToolStatus] = typer.Option(
        None, "--status", help="Filter by Draft, Building, or Deployed."
    ),
    published: Optional[bool] = typer.Option(
        None, "--published/--unpublished", help="Filter by publication state."
    ),
    limit: int = typer.Option(50, "--limit", min=1, max=100),
    cursor: Optional[str] = typer.Option(None, "--cursor", help="Opaque pagination cursor."),
) -> None:
    """List Custom Tools owned by your organization."""
    state = ctx.obj
    with state.sdk_client() as client:
        page = client.custom_tools.list(
            status=status, published=published, limit=limit, cursor=cursor
        )
    result = {
        "items": [_tool(item) for item in page.items],
        "nextCursor": page.next_cursor,
    }
    rows = [
        {
            "name": item.name,
            "status": str(item.status),
            "published": "yes" if item.published else "",
            "defaultVersion": item.default_version or "",
            "updatedAt": item.updated_at,
        }
        for item in page.items
    ]
    human = output.render_table(
        rows, ["name", "status", "published", "defaultVersion", "updatedAt"]
    )
    if page.next_cursor:
        human += f"\n\nMore results: pass --cursor {page.next_cursor}"
    output.emit(result, state.output, human=human)


@app.command()
def get(ctx: typer.Context, name: str = typer.Argument(..., help="Custom Tool name.")) -> None:
    """Inspect one Custom Tool."""
    state = ctx.obj
    with state.sdk_client() as client:
        tool = client.custom_tools.get(name)
    output.emit(_tool(tool), state.output, human=_tool_human(tool))


@app.command("test")
def test_tool(
    ctx: typer.Context,
    tool_name: str = typer.Argument(..., help="Custom Tool name."),
    version: str = typer.Option(
        ..., "--version", help="Numbered version from custom-tools versions (for example v3)."
    ),
    input: Optional[str] = typer.Option(
        None, "--input", "-i", help="Settings YAML/JSON file, or '-' for stdin."
    ),
    set_: list[str] = typer.Option([], "--set", help="Override a setting: key=value (repeatable)."),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Job name (default: generated)."),
) -> None:
    """Run a completed version as a test and include it in the website Test history.

    Returns after submission. Monitor with `tamarind status JOB` or `tamarind wait JOB`.
    """
    state = ctx.obj
    job_input = resolve_job_input(input, set_)
    if job_input.low_priority:
        raise ValidationError(
            "Custom tools can't run at low priority. Remove lowPriority from the input file."
        )
    tool_name = effective_job_type(tool_name, job_input.job_type)
    job_name = effective_job_name(name, job_input.job_name)
    with state.sdk_client() as client:
        job = client.custom_tools.get(tool_name).test(
            job_input.settings,
            version=version,
            name=job_name,
        )
    output.emit(
        {
            "jobName": job.job_name,
            "id": job.id,
            "type": job.job_type,
            "status": job.status,
            "createdAt": job.created_at,
        },
        state.output,
        human=f"Submitted test {job.job_name} ({job.status}).\nMonitor: tamarind status {job.job_name}",
    )


@app.command()
def create(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Unique Custom Tool name."),
    display_name: Optional[str] = typer.Option(None, "--display-name"),
    description: Optional[str] = typer.Option(None, "--description"),
    gpu_type: Optional[GpuType] = typer.Option(None, "--gpu-type"),
    memory: Optional[MemorySize] = typer.Option(None, "--memory"),
    cpu: Optional[int] = typer.Option(None, "--cpu", min=1),
) -> None:
    """Create an empty Custom Tool ready for a source build."""
    state = ctx.obj
    kwargs: dict[str, object] = {}
    for key, value in (
        ("display_name", display_name),
        ("description", description),
        ("gpu_type", gpu_type),
        ("memory", memory),
        ("cpu", cpu),
    ):
        if value is not None:
            kwargs[key] = value
    with state.sdk_client() as client:
        tool = client.custom_tools.create(name, **kwargs)
    output.emit(_tool(tool), state.output, human=f"created {tool.name}\n{_tool_human(tool)}")


@app.command()
def update(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    display_name: Optional[str] = typer.Option(None, "--display-name"),
    description: Optional[str] = typer.Option(None, "--description"),
    function: Optional[list[str]] = typer.Option(None, "--function", help="Repeatable."),
    gpu_type: Optional[GpuType] = typer.Option(None, "--gpu-type"),
    memory: Optional[MemorySize] = typer.Option(None, "--memory"),
    cpu: Optional[int] = typer.Option(None, "--cpu", min=1),
    home_disk_gi: Optional[int] = typer.Option(None, "--home-disk-gi", min=1),
    auto_publish: Optional[bool] = typer.Option(None, "--auto-publish/--no-auto-publish"),
    est_time: Optional[str] = typer.Option(None, "--est-time"),
    paper_url: Optional[str] = typer.Option(None, "--paper-url"),
    tag: Optional[list[str]] = typer.Option(None, "--tag", help="Repeatable."),
) -> None:
    """Update editable Custom Tool metadata and resource settings."""
    state = ctx.obj
    values: dict[str, object] = {
        "display_name": display_name,
        "description": description,
        "functions": function,
        "gpu_type": gpu_type,
        "memory": memory,
        "cpu": cpu,
        "home_disk_gi": home_disk_gi,
        "auto_publish": auto_publish,
        "est_time": est_time,
        "paper_url": paper_url,
        "tags": tag,
    }
    kwargs = {key: value for key, value in values.items() if value is not None}
    if not kwargs:
        raise ValidationError("No updates supplied.")
    with state.sdk_client() as client:
        tool = client.custom_tools.get(name).update(**kwargs)
    output.emit(_tool(tool), state.output, human=f"updated {tool.name}\n{_tool_human(tool)}")


@app.command()
def validate(
    ctx: typer.Context,
    folder: Path = typer.Argument(
        ..., exists=True, file_okay=False, readable=True, resolve_path=True
    ),
    tool: Optional[str] = typer.Option(
        None,
        "--tool",
        help="Also check that every secretEnvVars name has a saved value on this tool (asks the server).",
    ),
) -> None:
    """Validate a local Custom Tool source folder without uploading it."""
    state = ctx.obj
    report = validate_folder(folder)
    listed = report.secret_env_vars
    if tool is not None and listed:
        with state.sdk_client() as client:
            saved = client.custom_tools.get(tool).secret_env_names()
        report = ValidationReport(
            report.errors, report.warnings + unset_secret_env_problems(listed, saved), listed
        )
    result = _report(report)
    rows = [{"severity": "error", **_problem(item)} for item in report.errors] + [
        {"severity": "warning", **_problem(item)} for item in report.warnings
    ]
    human = (
        "valid"
        if report.valid and not rows
        else output.render_table(rows, ["severity", "code", "path", "message"])
    )
    output.emit(result, state.output, human=human)
    if not report.valid:
        raise typer.Exit(ExitCode.VALIDATION)


def _stage_build_folder(folder: Path, includes: list[Path]) -> tuple[Path, tempfile.TemporaryDirectory[str]]:
    tmp = tempfile.TemporaryDirectory(prefix="tamarind_build_")
    dest = Path(tmp.name)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".git")
    for item in folder.iterdir():
        target = dest / item.name
        if item.is_dir():
            shutil.copytree(item, target, ignore=ignore)
        else:
            shutil.copy2(item, target)
    for inc in includes:
        target = dest / inc.name
        if target.exists():
            tmp.cleanup()
            raise ValidationError(
                f"--include path {inc} collides with existing '{inc.name}' in {folder}"
            )
        if inc.is_dir():
            shutil.copytree(inc, target, ignore=ignore)
        else:
            shutil.copy2(inc, target)
    return dest, tmp


@app.command()
def build(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    folder: Path = typer.Argument(
        ..., exists=True, file_okay=False, readable=True, resolve_path=True
    ),
    include: Optional[list[Path]] = typer.Option(
        None,
        "--include",
        exists=True,
        readable=True,
        resolve_path=True,
        help="Repeatable local file or directory to copy into the build context (e.g. a shared Python package).",
    ),
    idempotency_key: Optional[str] = typer.Option(
        None, "--idempotency-key", help="Reuse this key when retrying an ambiguous build request."
    ),
    wait: bool = typer.Option(False, "--wait", help="Wait for the build to finish."),
    publish: bool = typer.Option(
        False, "--publish", help="Wait for the build to finish and publish the new Version."
    ),
    timeout: float = typer.Option(1800.0, "--timeout", min=0.001),
    poll_interval: float = typer.Option(2.0, "--poll-interval", min=0.001),
) -> None:
    """Validate, package, upload, and build a local source folder."""
    state = ctx.obj
    should_wait = wait or publish
    staged_tmp: Optional[tempfile.TemporaryDirectory[str]] = None
    build_dir = folder
    if include:
        build_dir, staged_tmp = _stage_build_folder(folder, include)
    try:
        with state.sdk_client() as client:
            result = client.custom_tools.get(name).build(build_dir, idempotency_key=idempotency_key)
            version = result.version
            if should_wait:
                try:
                    version = version.monitor(
                        timeout=timeout,
                        interval=poll_interval,
                        on_event=_event_printer(state.output),
                    )
                except TamarindError as exc:
                    raise _attach_version_context(exc, version=version, action=result.action) from exc
            published = False
            if publish:
                version.publish()
                published = True
    finally:
        if staged_tmp is not None:
            staged_tmp.cleanup()
    action_val = _value(result.action)
    payload: dict[str, Any] = {"action": action_val, "version": _version(version)}
    if publish:
        payload["published"] = published
    action_label = (
        "reuse_image (code-only overlay, Docker build skipped)"
        if action_val == "reuse_image"
        else str(action_val)
    )
    human = f"{action_label}: {_version_human(version)}"
    if published:
        human += f"\npublished {name}/{version.version}"
    elif not should_wait and not version.terminal:
        human += (
            f"\n\nReattach with `tamarind custom-tools version {name} {version.version} --wait`."
        )
    output.emit(payload, state.output, human=human)


@app.command()
def versions(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    status: Optional[PublicVersionStatus] = typer.Option(None, "--status"),
    limit: int = typer.Option(50, "--limit", min=1, max=100),
    cursor: Optional[str] = typer.Option(None, "--cursor", help="Opaque pagination cursor."),
) -> None:
    """List a Custom Tool's build versions."""
    state = ctx.obj
    with state.sdk_client() as client:
        page = client.custom_tools.get(name).versions(status=status, limit=limit, cursor=cursor)
    result = {"items": [_version(item) for item in page.items], "nextCursor": page.next_cursor}
    human = output.render_table(result["items"], ["version", "status", "origin", "createdAt"])
    if page.next_cursor:
        human += f"\n\nMore results: pass --cursor {page.next_cursor}"
    output.emit(result, state.output, human=human)


@app.command("version")
def get_version(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    version_number: str = typer.Argument(..., help="Numbered version, for example v3."),
    wait: bool = typer.Option(False, "--wait", help="Wait for this build to finish."),
    timeout: float = typer.Option(1800.0, "--timeout", min=0.001),
    poll_interval: float = typer.Option(2.0, "--poll-interval", min=0.001),
) -> None:
    """Inspect or wait for one exact Version."""
    state = ctx.obj
    with state.sdk_client() as client:
        version = _get_version(client, name, version_number)
        if wait:
            try:
                version = version.monitor(
                    timeout=timeout,
                    interval=poll_interval,
                    on_event=_event_printer(state.output),
                )
            except TamarindError as exc:
                raise _attach_version_context(exc, version=version) from exc
    output.emit(_version(version), state.output, human=_version_human(version))


_TERMINAL_BUILD_STATUSES = frozenset({"Complete", "Failed", "Canceled", "Cancelled"})


@app.command()
def logs(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    version_number: str = typer.Argument(..., help="Numbered version, for example v3."),
    cursor: Optional[str] = typer.Option(None, "--cursor", help="Resume from this log cursor."),
    follow: bool = typer.Option(
        False, "--follow", "-f", help="Keep polling and streaming logs until the build finishes."
    ),
    poll_interval: float = typer.Option(
        2.0, "--poll-interval", min=0.05, help="Seconds between polls when --follow is set."
    ),
) -> None:
    """Read build logs for an exact Version (or stream them with --follow)."""
    state = ctx.obj
    with state.sdk_client() as client:
        ver = _get_version(client, name, version_number)
        if not follow:
            page = ver.logs(cursor=cursor)
            result = {
                "items": [asdict(item) for item in page.items],
                "status": _value(page.status),
                "nextCursor": page.next_cursor,
                "error": asdict(page.error) if page.error is not None else None,
            }
            human = "\n".join(item.message for item in page.items) or "(no new logs)"
            if page.next_cursor:
                human += f"\n\nResume with --cursor {page.next_cursor}"
            output.emit(result, state.output, human=human)
            return

        all_items: list[dict[str, Any]] = []
        current_cursor = cursor
        last_page = None
        while True:
            page = ver.logs(cursor=current_cursor)
            last_page = page
            for item in page.items:
                all_items.append(asdict(item))
                if not state.output.json:
                    typer.echo(item.message)
            status_str = str(_value(page.status))
            advanced = page.next_cursor is not None and page.next_cursor != current_cursor
            if page.next_cursor is not None:
                current_cursor = page.next_cursor
            if status_str in _TERMINAL_BUILD_STATUSES and not advanced:
                break
            if not advanced:
                time.sleep(poll_interval)

        if state.output.json:
            assert last_page is not None
            output.emit(
                {
                    "items": all_items,
                    "status": _value(last_page.status),
                    "nextCursor": last_page.next_cursor,
                    "error": asdict(last_page.error) if last_page.error is not None else None,
                },
                state.output,
            )


@app.command()
def cancel(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    version_number: str = typer.Argument(..., help="Numbered version, for example v3."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation."),
) -> None:
    """Request cancellation of a queued or running build."""
    state = ctx.obj
    output.confirm_destructive(
        f"cancel Custom Tool build '{name}/{version_number}'", yes=yes, mode=state.output
    )
    with state.sdk_client() as client:
        version = _get_version(client, name, version_number).cancel()
    output.emit(
        _version(version), state.output, human=f"cancellation requested\n{_version_human(version)}"
    )


@app.command()
def publish(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    version_number: str = typer.Argument(..., help="Completed numbered version, for example v3."),
) -> None:
    """Publish a completed Version as the tool's organization-wide default."""
    state = ctx.obj
    with state.sdk_client() as client:
        tool = _get_version(client, name, version_number).publish()
    output.emit(
        _tool(tool), state.output, human=f"published {name}/{version_number}\n{_tool_human(tool)}"
    )


@app.command()
def delete(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation."),
) -> None:
    """Delete a Custom Tool and release its name for reuse."""
    state = ctx.obj
    output.confirm_destructive(
        f"permanently delete Custom Tool '{name}'", yes=yes, mode=state.output
    )
    with state.sdk_client() as client:
        client.custom_tools.get(name).delete()
    output.emit({"ok": True, "name": name}, state.output, human=f"deleted {name}")


secret_app = typer.Typer(
    no_args_is_help=True,
    help=(
        "Set, clear and list a tool's secret variables (config.json secretEnvVars). "
        "Values are write-only: they go in and are never shown again."
    ),
)
app.add_typer(secret_app, name="secret")

_ENV_NAME = re.compile(r"[A-Z][A-Z0-9_]{0,63}")


def _secret_names(tool: str, names: tuple[str, ...], mode: output.OutputMode, verb: str) -> None:
    listed = ", ".join(names) if names else "(none)"
    output.emit(
        {"name": tool, "names": list(names)},
        mode,
        human=f"{verb}\nvariables with a value: {listed}\nA change reaches runs at the tool's next build.",
    )


def _read_value(file: Optional[Path]) -> str:
    """The value from a file or piped stdin, never an argument: arguments land in shell history."""
    if file is not None:
        raw = file.read_text()
    elif output.is_stdin_tty():
        # getpass falls back to echoing the input (with a warning) when it can't hide it.
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                raw = getpass.getpass("Value (input hidden): ")
            except getpass.GetPassWarning:
                raise ValidationError(
                    "This terminal can't hide input; pass the value with --file or pipe it on stdin."
                ) from None
    else:
        raw = sys.stdin.read()
    value = raw[:-1] if raw.endswith("\n") else raw
    value = value[:-1] if value.endswith("\r") else value
    if not value:
        raise ValidationError("The value is empty.")
    return value


def _read_env_file(path: Path) -> dict[str, str | None]:
    """NAME=value lines; blank lines and # comments are skipped. Nothing is echoed back."""
    values: dict[str, str | None] = {}
    for number, line in enumerate(path.read_text().splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        name, sep, value = stripped.removeprefix("export ").partition("=")
        name = name.strip()
        if not sep or not _ENV_NAME.fullmatch(name):
            raise ValidationError(f"{path}:{number}: expected NAME=value with NAME in A-Z, 0-9, _")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if not value:
            raise ValidationError(f"{path}:{number}: {name} has an empty value")
        values[name] = value
    if not values:
        raise ValidationError(f"{path} sets no variables")
    return values


@secret_app.command("list")
def secret_list(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
) -> None:
    """List the secret variables that have a saved value (never the values)."""
    state = ctx.obj
    with state.sdk_client() as client:
        names = client.custom_tools.get(name).secret_env_names()
    _secret_names(name, names, state.output, f"{name}: {len(names)} secret variable(s) set")


@secret_app.command("set")
def secret_set(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    variable: Optional[str] = typer.Argument(
        None, help="Variable to set. Its value is read from --file, or from stdin."
    ),
    file: Optional[Path] = typer.Option(
        None, "--file", exists=True, dir_okay=False, help="Read the value from this file."
    ),
    env_file: Optional[Path] = typer.Option(
        None,
        "--env-file",
        exists=True,
        dir_okay=False,
        help="Set every NAME=value line of this file in one write.",
    ),
) -> None:
    """Save secret values for a tool. The value never goes on the command line.

    \b
      echo -n "$OPENAI_API_KEY" | tamarind custom-tools secret set my-tool OPENAI_API_KEY
      tamarind custom-tools secret set my-tool OPENAI_API_KEY --file key.txt
      tamarind custom-tools secret set my-tool --env-file .env.secrets
    """
    state = ctx.obj
    if env_file is not None:
        if variable is not None or file is not None:
            raise ValidationError(
                "--env-file sets its own variables; leave out VARIABLE and --file."
            )
        values = _read_env_file(env_file)
    else:
        if variable is None:
            raise ValidationError("Name the variable to set, or pass --env-file.")
        if not _ENV_NAME.fullmatch(variable):
            raise ValidationError("A variable name is A-Z, 0-9 and _, starting with a letter.")
        values = {variable: _read_value(file)}
    with state.sdk_client() as client:
        names = client.custom_tools.get(name).set_secret_env(values)
    _secret_names(name, names, state.output, f"saved {', '.join(sorted(values))} on {name}")


@secret_app.command("clear")
def secret_clear(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Custom Tool name."),
    variable: str = typer.Argument(..., help="Variable whose saved value to clear."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation."),
) -> None:
    """Clear one secret variable's saved value. Versions already built keep theirs."""
    state = ctx.obj
    output.confirm_destructive(
        f"clear {variable} on Custom Tool '{name}'", yes=yes, mode=state.output
    )
    with state.sdk_client() as client:
        names = client.custom_tools.get(name).clear_secret_env(variable)
    _secret_names(name, names, state.output, f"cleared {variable} on {name}")
