"""Hyperparameter specs and the `finetune` block shape.

Specs are plain dicts so that the same expression works in three places: as a decorator
argument at runtime, as a literal the platform's build can evaluate from source without importing the
user's script, and as JSON in config.json. The backend (tamarind-website
`custom_tool_finetune.py`) is the strict validator; this module keeps the shape and names.
"""

from __future__ import annotations

import copy
import re
from typing import Any, Callable, Mapping, Sequence

SCALAR_TYPES = ("float", "int", "string", "boolean")
CONDITIONAL_CHECK_TYPES = ("equals", "not-equals", "includes", "greaterThan", "lessThan")
MAX_CONDITIONALS = 8
_SETTING_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


class FinetuneSpecError(ValueError):
    """A decorator argument that cannot become a finetune block."""


def _spec(
    hp_type: str,
    default: Any,
    *,
    min: float | None = None,  # noqa: A002 - mirrors the config.json key
    max: float | None = None,  # noqa: A002
    options: Sequence[Any] | None = None,
    description: str | None = None,
    display_name: str | None = None,
    conditionals: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {"type": hp_type}
    if default is not None:
        out["default"] = default
    if min is not None:
        out["min"] = min
    if max is not None:
        out["max"] = max
    if options is not None:
        out["options"] = list(options)
    if description is not None:
        out["description"] = description
    if display_name is not None:
        out["displayName"] = display_name
    if conditionals is not None:
        out["conditionals"] = normalize_conditionals(conditionals)
    return out


def normalize_conditionals(value: Any) -> list[dict[str, Any]]:
    """`value` as a copied list of conditions, checked for shape only.

    Each is ``{"otherSettingName": <name>, "checkType": <kind>, "otherSettingValue": <value>}``,
    1 to 8 of them, and all must hold for the hyperparameter to be shown and submitted. The
    platform checks the values, that the named setting exists, and that no two settings depend
    on each other; this keeps the shape so a typo fails where it is written.
    """
    if not isinstance(value, (list, tuple)) or not 1 <= len(value) <= MAX_CONDITIONALS:
        raise FinetuneSpecError(
            f"conditionals must be a list of 1 to {MAX_CONDITIONALS} dicts "
            '{"otherSettingName": ..., "checkType": ..., "otherSettingValue": ...}'
        )
    out: list[dict[str, Any]] = []
    for i, entry in enumerate(value):
        if not isinstance(entry, Mapping):
            raise FinetuneSpecError(f"conditionals[{i}] must be a dict")
        name = entry.get("otherSettingName")
        if not isinstance(name, str) or not _SETTING_NAME.fullmatch(name):
            raise FinetuneSpecError(
                f"conditionals[{i}].otherSettingName must name another setting of this tool "
                "(letters, digits and underscores, not starting with a digit)"
            )
        if "checkType" in entry and entry["checkType"] not in CONDITIONAL_CHECK_TYPES:
            raise FinetuneSpecError(
                f"conditionals[{i}].checkType must be one of {list(CONDITIONAL_CHECK_TYPES)}"
            )
        out.append(copy.deepcopy(dict(entry)))
    return out


def Float(  # noqa: N802 - a constructor-like helper, read as a type
    default: float | None = None,
    min: float | None = None,  # noqa: A002
    max: float | None = None,  # noqa: A002
    *,
    description: str | None = None,
    display_name: str | None = None,
    conditionals: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """A float hyperparameter. `tm.Float(1e-4, 1e-6, 1e-2)` is default, min, max.

    `conditionals` shows it only while the other settings it names hold (see
    `normalize_conditionals`); the other helpers take it the same way.
    """
    return _spec(
        "float",
        default,
        min=min,
        max=max,
        description=description,
        display_name=display_name,
        conditionals=conditionals,
    )


def Int(  # noqa: N802
    default: int | None = None,
    min: int | None = None,  # noqa: A002
    max: int | None = None,  # noqa: A002
    *,
    description: str | None = None,
    display_name: str | None = None,
    conditionals: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """An integer hyperparameter."""
    return _spec(
        "int",
        default,
        min=min,
        max=max,
        description=description,
        display_name=display_name,
        conditionals=conditionals,
    )


def Str(  # noqa: N802
    default: str | None = None,
    *,
    description: str | None = None,
    display_name: str | None = None,
    conditionals: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """A free-text hyperparameter."""
    return _spec(
        "string",
        default,
        description=description,
        display_name=display_name,
        conditionals=conditionals,
    )


def Bool(  # noqa: N802
    default: bool | None = None,
    *,
    description: str | None = None,
    display_name: str | None = None,
    conditionals: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """An on/off hyperparameter."""
    return _spec(
        "boolean",
        default,
        description=description,
        display_name=display_name,
        conditionals=conditionals,
    )


def Choice(  # noqa: N802
    default: Any,
    options: Sequence[Any],
    *,
    description: str | None = None,
    display_name: str | None = None,
    conditionals: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """One of a fixed set. The type is read off the options: all ints, all numbers, or all strings."""
    values = list(options)
    if not values:
        raise FinetuneSpecError("Choice needs at least one option")
    if all(isinstance(v, bool) for v in values):
        raise FinetuneSpecError("use tm.Bool for an on/off hyperparameter")
    if all(isinstance(v, int) and not isinstance(v, bool) for v in values):
        hp_type = "int"
    elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values):
        hp_type = "float"
    elif all(isinstance(v, str) for v in values):
        hp_type = "string"
    else:
        raise FinetuneSpecError("Choice options must be all ints, all numbers, or all strings")
    return _spec(
        hp_type,
        default,
        options=values,
        description=description,
        display_name=display_name,
        conditionals=conditionals,
    )


SPEC_HELPERS: dict[str, Callable[..., dict[str, Any]]] = {
    "Float": Float,
    "Int": Int,
    "Str": Str,
    "Bool": Bool,
    "Choice": Choice,
}


def normalize_hyperparameters(value: Mapping[str, Any] | None) -> dict[str, dict[str, Any]]:
    """Each value a spec dict (from the helpers above) or a plain dict with a `type`."""
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise FinetuneSpecError(
            "hyperparameters must be a dict of name -> tm.Float(...) / tm.Int(...) / ..."
        )
    out: dict[str, dict[str, Any]] = {}
    for name, spec in value.items():
        if not isinstance(name, str):
            raise FinetuneSpecError(f"hyperparameter names must be strings, got {name!r}")
        if not isinstance(spec, Mapping) or spec.get("type") not in SCALAR_TYPES:
            raise FinetuneSpecError(
                f"hyperparameter {name!r}: use tm.Float(...), tm.Int(...), tm.Str(...), tm.Bool(...) "
                f"or tm.Choice(...), or a dict with a type in {list(SCALAR_TYPES)}"
            )
        out[name] = dict(spec)
        if spec.get("conditionals") is None:
            out[name].pop("conditionals", None)
        else:
            try:
                out[name]["conditionals"] = normalize_conditionals(spec["conditionals"])
            except FinetuneSpecError as exc:
                raise FinetuneSpecError(f"hyperparameter {name!r}: {exc}") from None
    return out


def normalize_objective(value: Any) -> dict[str, str] | None:
    """`("val/loss", "min")`, `"val/spearman"` (max), or `{"metric": ..., "mode": ...}`."""
    if value is None:
        return None
    if isinstance(value, str):
        return {"metric": value, "mode": "max"}
    if isinstance(value, (tuple, list)) and len(value) in (1, 2) and isinstance(value[0], str):
        mode = value[1] if len(value) == 2 else "max"
        if mode not in ("max", "min"):
            raise FinetuneSpecError('objective mode must be "max" or "min"')
        return {"metric": value[0], "mode": mode}
    if isinstance(value, Mapping) and isinstance(value.get("metric"), str):
        mode = value.get("mode", "max")
        if mode not in ("max", "min"):
            raise FinetuneSpecError('objective mode must be "max" or "min"')
        return {"metric": value["metric"], "mode": mode}
    raise FinetuneSpecError('objective must be ("<metric>", "max"|"min") or a metric name')


PLOT_TYPES = ("curve", "distribution", "scatter")
MAX_PLOTS = 12


def normalize_plots(plots: Any, hyperparameters: Mapping[str, Any]) -> list[dict[str, str]]:
    """The plots a tool's Runs tab and run page open with, checked as the platform checks them.

    Each is ``{"type": "curve" | "distribution" | "scatter", "metric": <logged metric>}``; a scatter
    also names ``"x"``, one of the tool's hyperparameters. At most 12.
    """
    if not isinstance(plots, (list, tuple)):
        raise FinetuneSpecError('plots must be a list of {"type": ..., "metric": ...} dicts')
    if len(plots) > MAX_PLOTS:
        raise FinetuneSpecError(f"at most {MAX_PLOTS} plots")
    out: list[dict[str, str]] = []
    for i, plot in enumerate(plots):
        if not isinstance(plot, Mapping):
            raise FinetuneSpecError(f"plots[{i}] must be a dict")
        unknown = set(plot) - {"type", "metric", "x"}
        if unknown:
            raise FinetuneSpecError(f"plots[{i}]: unknown keys {sorted(unknown)}")
        plot_type = plot.get("type")
        if plot_type not in PLOT_TYPES:
            raise FinetuneSpecError(f"plots[{i}].type must be one of {list(PLOT_TYPES)}")
        metric = plot.get("metric")
        if not isinstance(metric, str) or not metric:
            raise FinetuneSpecError(f"plots[{i}].metric must name a logged metric")
        entry = {"type": plot_type, "metric": metric}
        if plot_type == "scatter":
            x = plot.get("x")
            if not isinstance(x, str) or x not in hyperparameters:
                raise FinetuneSpecError(
                    f"plots[{i}].x must name one of the hyperparameters {sorted(hyperparameters)}"
                )
            entry["x"] = x
        elif plot.get("x") is not None:
            raise FinetuneSpecError(f"plots[{i}].x: only a scatter plot takes an x")
        out.append(entry)
    return out


def training_run_block(
    *,
    timeout_hours: float | None = None,
    hyperparameters: Mapping[str, Any] | None = None,
    objective: Any = None,
    artifact: str | None = None,
    plots: Any = None,
) -> dict[str, Any]:
    """The `finetune` keys a @training_run contributes, minus the entrypoint the caller adds."""
    block: dict[str, Any] = {"hyperparameters": normalize_hyperparameters(hyperparameters)}
    if timeout_hours is not None:
        if isinstance(timeout_hours, bool) or not isinstance(timeout_hours, (int, float)):
            raise FinetuneSpecError("timeout_hours must be a number")
        block["timeoutHours"] = timeout_hours
    normalized_objective = normalize_objective(objective)
    if normalized_objective is not None:
        block["objective"] = normalized_objective
    if artifact is not None:
        block["artifact"] = normalize_artifact(artifact)
    if plots is not None:
        block["plots"] = normalize_plots(plots, block["hyperparameters"])
    return block


def normalize_artifact(artifact: Any) -> str:
    """`artifact` in canonical form, refused if it could leave the run's output directory.

    Mirrors the platform's parser: empty and "." segments are dropped, so "checkpoints/./best"
    is "checkpoints/best"; absolute paths, ".." and hidden directories are refused.
    """
    if not isinstance(artifact, str) or not artifact.strip():
        raise FinetuneSpecError("artifact must be a relative directory under the run's output")
    text = artifact.strip()
    parts = [part for part in text.split("/") if part and part != "."]
    # Backslashes and ":" are refused outright: on a Windows laptop they are a separator and a
    # drive (C:/x, ..\x, \\host\share), so a path that is relative on Linux escapes there.
    if (
        text.startswith("/")
        or "\\" in text
        or ":" in text
        or not parts
        or any(part == ".." or part.startswith(".") for part in parts)
    ):
        raise FinetuneSpecError(
            f"artifact {artifact!r} must be a relative directory under the run's output, "
            "with no '..' or hidden directories"
        )
    return "/".join(parts)


def predictor_block(
    *,
    gpu: str | None = None,
    memory: str | None = None,
    inputs: Mapping[str, str] | Sequence[Mapping[str, Any]] | None = None,
    outputs: Mapping[str, str] | None = None,
    serves_models_from: Sequence[str] | None = None,
    task: str | None = None,
) -> dict[str, Any]:
    """The `finetune.predictor` keys a @predictor contributes, minus the class the caller adds.

    `inputs={"sequence": "sequence"}` is shorthand for one input per entry; a list of full input
    dicts is passed through. `outputs={"affinity": "number"}` becomes the primary predictions CSV.
    `task` is the prediction's task type (for example "score"); with `outputs` it gives the
    predictions a result contract the platform ingests, pipes and benchmarks.
    `serves_models_from` names the training tools whose models this class may serve when the
    predictor is deployed as its own tool (a different image); by default it serves the models of
    the tool it is deployed in.
    """
    block: dict[str, Any] = {}
    if task is not None:
        if not isinstance(task, str) or not task.strip():
            raise FinetuneSpecError('task must be a non-empty string such as "score"')
        block["taskType"] = task.strip()
    if serves_models_from is not None:
        if isinstance(serves_models_from, str) or not all(
            isinstance(name, str) and name.strip() for name in serves_models_from
        ):
            raise FinetuneSpecError("serves_models_from must be a list of tool names")
        block["servesModelsFrom"] = [name.strip() for name in serves_models_from]
    if gpu is not None:
        block["gpuType"] = gpu
    if memory is not None:
        block["memory"] = memory
    if inputs is not None:
        if isinstance(inputs, Mapping):
            block["inputs"] = [
                {"name": name, "type": kind, "required": True} for name, kind in inputs.items()
            ]
        else:
            block["inputs"] = [dict(entry) for entry in inputs]
    if outputs is not None:
        if not isinstance(outputs, Mapping) or not outputs:
            raise FinetuneSpecError("outputs must be a dict of column name -> column type")
        block["producedOutputs"] = [
            {
                "type": "csv",
                "name": "predictions",
                "path": "predictions.csv",
                "primary": True,
                "columns": [{"name": name, "type": kind} for name, kind in outputs.items()],
            }
        ]
    return block


def evaluator_block(
    *, metrics: Mapping[str, str] | None = None, aggregate: str = "mean"
) -> dict[str, Any]:
    """Runtime-only metadata for @evaluator; the block stores just the reference."""
    out: dict[str, Any] = {"aggregate": aggregate}
    if metrics is not None:
        for name, better in metrics.items():
            if better not in ("max", "min"):
                raise FinetuneSpecError(f'metric {name!r}: direction must be "max" or "min"')
        out["metrics"] = dict(metrics)
    return out
