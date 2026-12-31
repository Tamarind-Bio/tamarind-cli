"""Archive-local Custom Tool checks; the server owns config semantics."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import NoReturn

from tamarind.custom_tools.packaging import (
    SourceTree,
    inspect_source_tree,
    validate_source_tree_manifest,
)
from tamarind.errors import CustomToolUploadError


_NETWORK_PATTERN = re.compile(
    r"\b(?:curl|wget)\b[^\r\n;&|]*\bhttps?://|"
    r"\b(?:requests|httpx)\.(?:get|post)\s*\(|"
    r"\burllib\.request\.urlopen\s*\(",
    re.IGNORECASE,
)
_MAX_NETWORK_SCAN_BYTES = 1024 * 1024
_MAX_CONFIG_BYTES = 8 * 1024 * 1024


def _reject_json_constant(value: str) -> NoReturn:
    raise ValueError(f"non-standard JSON constant {value!r}")


def _object_without_duplicate_members(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for name, member in pairs:
        if name in value:
            raise ValueError(f"duplicate JSON object member {name!r}")
        value[name] = member
    return value


def _load_strict_json(raw: str) -> object:
    return json.loads(
        raw,
        parse_constant=_reject_json_constant,
        object_pairs_hook=_object_without_duplicate_members,
    )


@dataclass(frozen=True)
class ValidationProblem:
    code: str
    path: str
    message: str


@dataclass(frozen=True)
class ValidationReport:
    errors: tuple[ValidationProblem, ...] = ()
    warnings: tuple[ValidationProblem, ...] = ()
    # config.json ``secretEnvVars``, read from the inspected snapshot.
    secret_env_vars: tuple[str, ...] = ()

    @property
    def valid(self) -> bool:
        return not self.errors


def validate_folder(folder: str | Path) -> ValidationReport:
    try:
        tree = inspect_source_tree(folder)
    except CustomToolUploadError as exc:
        return ValidationReport(
            errors=(ValidationProblem(code="invalid_source_tree", path=".", message=str(exc)),)
        )
    return validate_source_tree(tree)


def validate_source_tree(tree: SourceTree) -> ValidationReport:
    """Check only facts available from the exact archive snapshot."""
    try:
        validate_source_tree_manifest(tree)
    except CustomToolUploadError as exc:
        return ValidationReport(
            errors=(ValidationProblem(code="invalid_source_tree", path=".", message=str(exc)),)
        )
    errors: list[ValidationProblem] = []
    warnings: list[ValidationProblem] = []

    def error(code: str, path: str, message: str) -> None:
        errors.append(ValidationProblem(code=code, path=path, message=message))

    def warning(code: str, path: str, message: str) -> None:
        warnings.append(ValidationProblem(code=code, path=path, message=message))

    files = {source_file.relative: source_file for source_file in tree.files}
    if "Dockerfile" not in files:
        error("required_file_missing", "Dockerfile", "Dockerfile is required")

    if "run.sh" not in files:
        warning(
            "run_script_missing",
            "run.sh",
            "run.sh is recommended because the Custom Tool runtime invokes it directly",
        )

    config: dict[str, object] = {}
    config_file = files.get("config.json")
    if config_file is None:
        error(
            "required_file_missing", "config.json", "config.json is required to build a Custom Tool"
        )
    else:
        if config_file.size > _MAX_CONFIG_BYTES:
            error(
                "config_too_large",
                "config.json",
                f"config.json exceeds the {_MAX_CONFIG_BYTES}-byte local validation limit",
            )
        else:
            try:
                value = _load_strict_json(config_file.read_text())
            except CustomToolUploadError as exc:
                error("invalid_source_tree", ".", str(exc))
                return ValidationReport(tuple(errors), tuple(warnings))
            except (OSError, UnicodeError, ValueError, RecursionError) as exc:
                error("invalid_json", "config.json", f"config.json is not valid JSON: {exc}")
            else:
                if not isinstance(value, dict):
                    error("invalid_config", "config.json", "config.json must contain a JSON object")
                else:
                    config = value
                    _validate_config_fields(config, error)

    runtime_files = [
        source_file
        for source_file in tree.files
        if source_file.relative == "run.sh"
        or ("/" not in source_file.relative and source_file.path.suffix == ".py")
    ]
    hf_offline = _has_hf_offline_guard(files)
    # A tool that lists hosts may call them; the server checks the list itself.
    for candidate in [] if allowed_hosts(config) else runtime_files:
        if candidate.size > _MAX_NETWORK_SCAN_BYTES:
            continue
        try:
            text = candidate.read_text()
        except CustomToolUploadError as exc:
            error("invalid_source_tree", ".", str(exc))
            return ValidationReport(tuple(errors), tuple(warnings))
        except (OSError, UnicodeError):
            continue
        if _NETWORK_PATTERN.search(text):
            warning(
                "runtime_network_access",
                candidate.relative,
                "Runtime network access is blocked unless config.json lists the host under "
                "network.allowedHosts; bake dependencies into the image or use platform inputs",
            )
        if (
            not hf_offline
            and candidate.path.suffix == ".py"
            and _HF_FROM_PRETRAINED_PATTERN.search(text)
            and not _HF_OFFLINE_PATTERN.search(text)
        ):
            warning(
                "runtime_hf_hub_access",
                candidate.relative,
                "from_pretrained() may attempt outbound Hugging Face Hub requests (including hub "
                "kernels in transformers 5.x) in air-gapped containers; set HF_HUB_OFFLINE=1, "
                "local_files_only=True (and use_kernels=False) or allowlist hosts in network.allowedHosts",
            )

    return ValidationReport(tuple(errors), tuple(warnings), _secret_env_vars(config))


from tamarind.custom_tools._generated.models.public_custom_tool_gputype import (
    PublicCustomToolGputype,
)
from tamarind.custom_tools._generated.models.public_custom_tool_memory import (
    PublicCustomToolMemory,
)

_ALLOWED_GPU_TYPES = frozenset(g.value for g in PublicCustomToolGputype)
_MULTI_GPU_TYPES = frozenset({"L40S", "A100", "H100", "H200", "B200"})
_ALLOWED_GPU_COUNTS = (1, 4, 8)
_ALLOWED_MEMORY_OPTIONS = tuple(
    sorted(
        {m.value for m in PublicCustomToolMemory} | {"16Gi", "340Gi", "512Gi", "1024Gi"},
        key=lambda v: int(v.removesuffix("Gi")),
    )
)
_ALLOWED_MEMORY_SET = frozenset(_ALLOWED_MEMORY_OPTIONS)
_HF_FROM_PRETRAINED_PATTERN = re.compile(r"\.from_pretrained\s*\(")
_HF_OFFLINE_PATTERN = re.compile(
    r"\b(?:HF_HUB_OFFLINE|TRANSFORMERS_OFFLINE)\s*=\s*['\"]?1\b|local_files_only\s*=\s*True"
)


def _validate_config_fields(
    config: dict[str, object],
    error: object,
) -> None:
    """Fast local checks matching the server's Custom Tool resource & input contract."""
    assert callable(error)
    gpu_type = config.get("gpuType")
    if gpu_type is not None:
        if not isinstance(gpu_type, str) or gpu_type not in _ALLOWED_GPU_TYPES:
            error(
                "invalid_gpu_type",
                "config.json",
                f"gpuType {gpu_type!r} is not one of {sorted(_ALLOWED_GPU_TYPES)}",
            )

    memory = config.get("memory")
    if memory is not None:
        if not isinstance(memory, str) or memory not in _ALLOWED_MEMORY_SET:
            error(
                "invalid_memory",
                "config.json",
                f"memory {memory!r} is not one of {list(_ALLOWED_MEMORY_OPTIONS)}",
            )

    gpu_count = config.get("gpuCount")
    if gpu_count is not None:
        if isinstance(gpu_count, bool) or not isinstance(gpu_count, int) or gpu_count not in _ALLOWED_GPU_COUNTS:
            error(
                "invalid_gpu_count",
                "config.json",
                f"gpuCount {gpu_count!r} is not one of {list(_ALLOWED_GPU_COUNTS)}",
            )
        elif gpu_count > 1 and isinstance(gpu_type, str) and gpu_type not in _MULTI_GPU_TYPES:
            error(
                "invalid_gpu_count",
                "config.json",
                f"gpuCount {gpu_count} needs gpuType to be one of {sorted(_MULTI_GPU_TYPES)}, got {gpu_type!r}",
            )

    cpu = config.get("cpu")
    if cpu is not None:
        if isinstance(cpu, bool) or not isinstance(cpu, int) or not (1 <= cpu <= 128):
            error(
                "invalid_cpu",
                "config.json",
                f"cpu {cpu!r} must be an integer between 1 and 128",
            )

    disk_gi = config.get("diskGi")
    if disk_gi is not None:
        if isinstance(disk_gi, bool) or not isinstance(disk_gi, int) or (disk_gi != 0 and not (10 <= disk_gi <= 200)):
            error(
                "invalid_disk_gi",
                "config.json",
                f"diskGi {disk_gi!r} must be 0 (Auto) or an integer between 10 and 200",
            )
        elif isinstance(gpu_type, str) and gpu_type in {"None", "T4"} and disk_gi > 100:
            error(
                "invalid_disk_gi",
                "config.json",
                f"diskGi {disk_gi} exceeds the 100 GiB limit for gpuType {gpu_type!r}",
            )

    inputs = config.get("inputs")
    if isinstance(inputs, list):
        for idx, item in enumerate(inputs):
            if not isinstance(item, dict) or item.get("type") != "file":
                continue
            exts = item.get("extension")
            if (
                not isinstance(exts, list)
                or not exts
                or not all(isinstance(e, str) and e and not e.startswith(".") and e == e.lower() for e in exts)
            ):
                name = item.get("name") or f"inputs[{idx}]"
                error(
                    "invalid_file_extension",
                    "config.json",
                    f"file input {name!r} must list lowercase extensions without a leading dot (e.g. [\"csv\"])",
                )


def _has_hf_offline_guard(files: dict[str, object]) -> bool:
    for name in ("Dockerfile", "run.sh"):
        sf = files.get(name)
        if sf is None or getattr(sf, "size", 0) > _MAX_NETWORK_SCAN_BYTES:
            continue
        try:
            text = sf.read_text()  # type: ignore[attr-defined]
        except (CustomToolUploadError, OSError, UnicodeError):
            continue
        if _HF_OFFLINE_PATTERN.search(text):
            return True
    return False


def _secret_env_vars(config: dict[str, object]) -> tuple[str, ...]:
    names = config.get("secretEnvVars")
    return tuple(n for n in names if isinstance(n, str)) if isinstance(names, list) else ()


def allowed_hosts(config: dict[str, object]) -> list[str]:
    network = config.get("network")
    hosts = network.get("allowedHosts") if isinstance(network, dict) else None
    return [h for h in hosts if isinstance(h, str)] if isinstance(hosts, list) else []


def unset_secret_env_problems(
    listed: tuple[str, ...], saved: tuple[str, ...]
) -> tuple[ValidationProblem, ...]:
    """A build is refused while ``secretEnvVars`` lists a name with no saved value."""
    return tuple(
        ValidationProblem(
            code="secret_env_unset",
            path="config.json",
            message=(
                f"{name} has no saved value; set it with "
                f"`tamarind custom-tools secret set <tool> {name}` or in the tool's Config tab"
            ),
        )
        for name in listed
        if name not in saved
    )
