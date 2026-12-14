"""The four decorators. They attach metadata and return the object as it was, with two exceptions.
The training function learns one thing: in prediction mode (``TAMARIND_MODE=predict``, set by the
platform when a job serves a trained model) calling it runs the ``@tm.predictor`` class instead.
And calling the splitter records the datasets it produced (``tamarind/finetune/datasets.py``).

The platform never calls through a decorator: at build time it reads the decorator arguments
out of the uploaded source (without importing it) and stores the `finetune` block they describe
on the tool's version, leaving the source as it was; at run time it invokes the entrypoint the
block names. So a decorated
script runs identically on a laptop, where the decorators only register defaults for
`tm.hyperparameters()` and the evaluator for `tm.evaluate()`.

Every argument must be a literal: a number, string, bool, tuple, list or dict of those, or one
of the `tm.Float` / `tm.Int` / `tm.Str` / `tm.Bool` / `tm.Choice` helpers with literal
arguments. The build refuses anything else with the file and line, because the config is
needed before the image that holds the script's dependencies exists.
"""

from __future__ import annotations

import functools
import inspect
import sys
from typing import Any, Callable, Mapping, Sequence, TypeVar

from tamarind.finetune import spec as _spec

F = TypeVar("F", bound=Callable[..., Any])
C = TypeVar("C", bound=type)

METADATA_ATTR = "__tamarind_finetune__"

# What the most recent decorators declared, for the runtime helpers. Keyed by kind so a script
# with one of each (the normal case) resolves without the caller naming anything.
_registry: dict[str, Any] = {}


def _attach(obj: Any, kind: str, metadata: dict[str, Any]) -> None:
    record = {"kind": kind, **metadata}
    setattr(obj, METADATA_ATTR, record)
    _registry[kind] = {"target": obj, **record}


def registered(kind: str) -> dict[str, Any] | None:
    """The most recently decorated object of `kind`, with its metadata, or None."""
    return _registry.get(kind)


def reset_registry() -> None:
    _registry.clear()


def training_run(
    *,
    gpu: str | None = None,
    gpu_count: int | None = None,
    memory: str | None = None,
    cpu: int | None = None,
    training_timeout_hours: float | None = None,
    timeout_hours: float | None = None,
    hyperparameters: Mapping[str, Any] | None = None,
    objective: Any = None,
    artifact: str | None = None,
    plots: Any = None,
) -> Callable[[F], F]:
    """Mark the function the platform invokes to train.

        @tm.training_run(gpu="A100", training_timeout_hours=12,
                         hyperparameters={"lr": tm.Float(1e-4, 1e-6, 1e-2), "epochs": tm.Int(10)},
                         objective=("val/spearman", "max"), artifact="checkpoints/best")
        def main():
            cfg = tm.hyperparameters()
            ...

    `gpu`, `memory` and `cpu` set the tool's resources (config.json `gpuType`, `memory`, `cpu`).
    `gpu_count` asks for several GPUs of that one type for each training run (config.json
    `gpuCount`): 1 or 4, on "L40S", "A100" and "H100" only. The platform checks it, and it gives the run
    the GPUs, not the processes: the script starts one process per GPU itself (torchrun, say),
    and `tm.log` and `tm.checkpoint` then write from rank 0 only.
    `training_timeout_hours` caps each training run of the tool (`finetune.trainingTimeoutHours`);
    it does not cap prediction jobs that serve the trained model, which config.json
    `maxRuntimeSeconds` caps like any other job. `timeout_hours` is its old name, still accepted;
    giving both with different values raises FinetuneSpecError.
    `hyperparameters` become submit-form settings and the sweep axes; the script reads the
    chosen values with `tm.hyperparameters()`. `objective` names the metric, and whether higher
    ("max") or lower ("min") is better, that picks which `tm.checkpoint` becomes the model.
    `artifact` is the directory under the run's output registered as the model when the run
    saved no checkpoints (default "model"). `plots` are the plots the tool's Runs tab and run
    page open with (each viewer can change them): ``{"type": "curve", "metric": m}`` (a metric
    over the run's steps), ``{"type": "distribution", "metric": m}`` (its best-checkpoint values
    across runs) or ``{"type": "scatter", "metric": m, "x": hyperparameter}``.
    """
    block = _spec.training_run_block(
        training_timeout_hours=training_timeout_hours,
        timeout_hours=timeout_hours,
        hyperparameters=hyperparameters,
        objective=objective,
        artifact=artifact,
        plots=plots,
    )
    resources = {
        k: v
        for k, v in (("gpuType", gpu), ("gpuCount", gpu_count), ("memory", memory), ("cpu", cpu))
        if v is not None
    }

    def decorate(fn: F) -> F:
        @functools.wraps(fn)
        def entry(*args: Any, **kwargs: Any) -> Any:
            # A prediction job runs the same image and the same `run.sh`, so the switch lives
            # here: the platform sets the mode and the predictor class, and the training body
            # is not entered. Imported lazily so a laptop run never pays for it.
            from tamarind.finetune import predict as _predict

            if _predict.is_predicting():
                print(
                    "[tamarind] prediction mode: serving the @tm.predictor class instead of "
                    f"training with {fn.__name__}()",
                    file=sys.stderr,
                )
                _predict.run_from_environment()
                return None
            return fn(*args, **kwargs)

        _attach(entry, "training_run", {"block": block, "resources": resources})
        return entry  # type: ignore[return-value]

    return decorate


def predictor(
    *,
    gpu: str | None = None,
    memory: str | None = None,
    inputs: Mapping[str, str] | Sequence[Mapping[str, Any]] | None = None,
    outputs: Mapping[str, str] | None = None,
    serves_models_from: Sequence[str] | None = None,
    task: str | None = None,
) -> Callable[[C], C]:
    """Mark the class that serves the trained artifact.

        @tm.predictor(gpu="L4", task="score",
                      inputs={"sequence": "sequence"}, outputs={"affinity": "number"})
        class BindingModel:
            def load(self, artifact_dir): ...
            def predict(self, inputs): ...   # -> {"affinity": 0.42} or a list of such dicts
            def embed(self, inputs): ...     # optional

    `load` and `predict` are required; `embed` turns on feature extraction. With `inputs` and
    `outputs` the trained model becomes a custom tool endpoint the API, pipelines and benchmarks
    can call: a prediction job stages the model's weights, calls `load(weights_dir)` then
    `predict(inputs)` with each declared input by name, and writes the returned columns to
    `predictions.csv`. `task` names the prediction's task type ("score" for a property
    predictor); with `outputs` it gives the predictions a result contract, so they are ingested
    as molecule properties and read by pipelines and benchmarks. `serves_models_from` lists the
    training tools whose models this class may serve when it is deployed as a separate tool; by
    default it serves its own tool's models.
    """
    block = _spec.predictor_block(
        gpu=gpu,
        memory=memory,
        inputs=inputs,
        outputs=outputs,
        serves_models_from=serves_models_from,
        task=task,
    )

    def decorate(cls: C) -> C:
        for required in ("load", "predict"):
            if not callable(getattr(cls, required, None)):
                raise _spec.FinetuneSpecError(
                    f"@tm.predictor class {cls.__name__} needs a callable {required}()"
                )
        _attach(cls, "predictor", {"block": block})
        return cls

    return decorate


def evaluator(
    fn: F | None = None,
    *,
    metrics: Mapping[str, str] | None = None,
    aggregate: str = "mean",
) -> Any:
    """Mark the scoring function: `score(predictions, truths) -> {metric: value}`.

    `metrics` names each returned metric's direction ({"spearman": "max", "mae": "min"}). The
    same function validates during training (`tm.evaluate`) and scores a benchmark.
    """
    metadata = _spec.evaluator_block(metrics=metrics, aggregate=aggregate)

    def decorate(target: F) -> F:
        _attach(target, "evaluator", metadata)
        return target

    return decorate(fn) if fn is not None else decorate


def _dataset_argument(
    target: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any]
) -> Any:
    """The dataset a splitter was called with: its FIRST parameter, however it was passed.

    `split(rows, seed=3)` and `split(seed=3, dataset=rows)` both mean `rows`; the order keywords
    were written in says nothing. When the first parameter was not passed at all (it took its
    default), the answer is NO_DATASET, and a split given as row positions is then not recorded.
    """
    from tamarind.finetune import datasets as _datasets

    if args:
        return args[0]
    try:
        first = next(iter(inspect.signature(target).parameters.values()), None)
    except (TypeError, ValueError):  # a callable with no readable signature
        first = None
    if first is not None and first.kind in (first.POSITIONAL_OR_KEYWORD, first.KEYWORD_ONLY):
        if first.name in kwargs:
            return kwargs[first.name]
    return _datasets.NO_DATASET


def splitter(fn: F | None = None) -> Any:
    """Mark a custom split: `split(dataset) -> (train, validation)` or `(train, validation, test)`.

    Each part is a list of row positions into `dataset`, a boolean mask over it, or the rows
    themselves. Calling the function records what it returned (a fingerprint of each part's rows
    and their count, as `tm.log_dataset` does), so runs that split the same way are compared as
    scored on the same data with nothing else to write. The result is returned unchanged, and a
    result of another shape is simply not recorded.
    """

    def decorate(target: F) -> F:
        @functools.wraps(target)
        def split(*args: Any, **kwargs: Any) -> Any:
            parts = target(*args, **kwargs)
            try:
                # Imported lazily: the decorators are read at build time, the runtime is not.
                from tamarind.finetune import datasets as _datasets

                _datasets.report_split(_dataset_argument(target, args, kwargs), parts)
            except Exception as exc:  # noqa: BLE001 - recording must never end a training run
                print(f"[tamarind] could not record the split's datasets: {exc}", file=sys.stderr)
            return parts

        _attach(split, "splitter", {})
        return split  # type: ignore[return-value]

    return decorate(fn) if fn is not None else decorate
