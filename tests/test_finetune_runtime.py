from __future__ import annotations

import json
import math
from pathlib import Path
import tempfile

import pytest

import tamarind as tm
from tamarind.finetune import FinetuneSpecError, decorators, runtime


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    decorators.reset_registry()
    for name in (
        runtime.ENV_RUN_DIR,
        runtime.ENV_HYPERPARAMETERS,
        runtime.ENV_METRICS_FILE,
        runtime.ENV_ARTIFACT_DIR,
        runtime.ENV_RANK,
        runtime.ENV_LOCAL_RANK,
        "lr",
        "epochs",
        "rank",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(runtime, "_managed", [])
    monkeypatch.setattr(runtime, "_next_index", 0)
    monkeypatch.setattr(runtime, "_scratch", None)
    monkeypatch.delenv(runtime.ENV_OBJECTIVE, raising=False)
    yield
    decorators.reset_registry()


def _declare():
    @tm.training_run(
        hyperparameters={
            "lr": tm.Float(1e-3),
            "epochs": tm.Int(5),
            "on": tm.Bool(False),
            "tag": tm.Str("a"),
        },
        artifact="ckpt",
    )
    def main():
        return "ran"

    return main


def test_decorators_return_a_callable_that_runs_the_body_and_record_metadata() -> None:
    main = _declare()
    assert main() == "ran"
    record = getattr(main, decorators.METADATA_ATTR)
    assert record["kind"] == "training_run"
    assert record["block"]["artifact"] == "ckpt"
    assert decorators.registered("training_run")["target"] is main


def test_gpu_count_goes_on_the_resources_only_when_given() -> None:
    @tm.training_run(gpu="A100", memory="64Gi", cpu=8)
    def one():
        return None

    assert getattr(one, decorators.METADATA_ATTR)["resources"] == {
        "gpuType": "A100",
        "memory": "64Gi",
        "cpu": 8,
    }

    @tm.training_run(gpu="A100", gpu_count=4, memory="64Gi", cpu=8)
    def four():
        return None

    assert getattr(four, decorators.METADATA_ATTR)["resources"] == {
        "gpuType": "A100",
        "gpuCount": 4,
        "memory": "64Gi",
        "cpu": 8,
    }
    assert decorators.registered("training_run")["resources"]["gpuCount"] == 4
    # Inference runs on one GPU, so the predictor takes no count.
    with pytest.raises(TypeError):
        tm.predictor(gpu="L4", gpu_count=4)  # type: ignore[call-arg]


def test_predictor_requires_load_and_predict() -> None:
    with pytest.raises(tm.finetune.FinetuneSpecError, match="needs a callable predict"):

        @tm.predictor()
        class Half:
            def load(self, d): ...


def test_config_off_platform_is_defaults_then_env(monkeypatch: pytest.MonkeyPatch) -> None:
    _declare()
    assert tm.hyperparameters() == {"lr": 1e-3, "epochs": 5, "on": False, "tag": "a"}
    monkeypatch.setenv("epochs", "7")
    monkeypatch.setenv("lr", "0.5")
    assert tm.hyperparameters() == {"lr": 0.5, "epochs": 7, "on": False, "tag": "a"}
    monkeypatch.setenv("on", "yes")
    assert tm.hyperparameters()["on"] is True
    monkeypatch.setenv("on", "treu")  # a typo is ignored like a malformed int, never read as False
    assert tm.hyperparameters()["on"] is False
    monkeypatch.setenv("on", "off")
    assert tm.hyperparameters()["on"] is False
    assert not tm.is_platform()


def test_config_on_platform_reads_the_typed_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _declare()
    run = tmp_path / "out"
    hp = tmp_path / "hp.json"
    hp.write_text(json.dumps({"lr": 2e-4, "epochs": 3, "undeclared": 1}))
    monkeypatch.setenv(runtime.ENV_RUN_DIR, str(run))
    monkeypatch.setenv(runtime.ENV_HYPERPARAMETERS, str(hp))
    monkeypatch.setenv("epochs", "99")  # the file wins over the env var on the platform
    assert tm.is_platform()
    assert tm.hyperparameters() == {"lr": 2e-4, "epochs": 3, "on": False, "tag": "a"}


def test_config_without_declaration_returns_the_whole_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    hp = tmp_path / "hp.json"
    hp.write_text(json.dumps({"anything": 1}))
    monkeypatch.setenv(runtime.ENV_HYPERPARAMETERS, str(hp))
    assert tm.hyperparameters() == {"anything": 1}


def test_log_appends_json_lines_and_nulls_non_finite(tmp_path: Path) -> None:
    tm.log({"train/loss": 0.5}, step=1)
    tm.log({"train/loss": math.nan, "val/spearman": float("inf")}, step=2, lr=1e-3)
    lines = [
        json.loads(line)
        for line in (tmp_path / "tamarind_run" / "metrics.jsonl").read_text().splitlines()
    ]
    assert lines[0]["step"] == 1
    assert lines[0]["train/loss"] == 0.5
    assert "time" in lines[0]
    assert lines[1] == {**lines[1], "train/loss": None, "val/spearman": None, "lr": 1e-3, "step": 2}


def test_log_honours_the_platform_metrics_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    target = tmp_path / "deep" / "m.jsonl"
    monkeypatch.setenv(runtime.ENV_METRICS_FILE, str(target))
    tm.log({"a": 1})
    assert json.loads(target.read_text())["a"] == 1


def test_artifact_dir_follows_the_platform_for_a_hand_written_block(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # No decorators at all: the block was written by hand in config.json.
    run = tmp_path / "out"
    monkeypatch.setenv(runtime.ENV_RUN_DIR, str(run))
    monkeypatch.setenv(runtime.ENV_ARTIFACT_DIR, str(run / "checkpoints" / "best"))
    assert tm.artifact_dir() == run / "checkpoints" / "best"
    assert tm.artifact_dir().is_dir()
    # A checkpoint gets its own directory, not the artifact dir (registration picks among them).
    assert tm.checkpoint(step=1) == run / "checkpoints" / "step-00000001"
    # The platform's pin wins over a decorator default that disagrees.
    _declare()
    assert tm.artifact_dir() == run / "checkpoints" / "best"


def test_log_never_raises(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("x")
    monkeypatch.setenv(runtime.ENV_METRICS_FILE, str(blocker / "cannot" / "nest"))
    tm.log({"a": 1})  # a path under a regular file cannot be created


def test_checkpoint_records_path_step_and_metrics(tmp_path: Path) -> None:
    _declare()
    target = tm.checkpoint(step=3, metrics={"val/loss": 0.2})
    assert target == tmp_path / "tamarind_run" / "checkpoints" / "step-00000003"
    assert target.is_dir()
    other = tm.checkpoint("epoch_2", step=2)
    assert other == tmp_path / "tamarind_run" / "epoch_2"
    records = [
        json.loads(line)
        for line in (tmp_path / "tamarind_run" / "checkpoints.jsonl").read_text().splitlines()
    ]
    assert records[0]["step"] == 3
    assert records[0]["metrics"] == {"val/loss": 0.2}
    assert records[0]["path"] == str(target)
    assert records[1]["path"] == str(other)


def test_evaluate_calls_the_registered_evaluator() -> None:
    @tm.evaluator(metrics={"mae": "min"})
    def score(predictions, truths):
        return {"mae": sum(abs(p - t) for p, t in zip(predictions, truths)) / len(truths)}

    assert tm.evaluate([1.0, 2.0], [1.5, 2.5]) == {"mae": 0.5}


def test_evaluate_without_an_evaluator_is_an_error() -> None:
    with pytest.raises(RuntimeError, match="no @tm.evaluator"):
        tm.evaluate([], [])


def test_evaluator_direction_is_checked() -> None:
    with pytest.raises(tm.finetune.FinetuneSpecError, match='direction must be "max" or "min"'):
        tm.evaluator(metrics={"x": "up"})


def test_top_level_exports_resolve_lazily() -> None:
    assert "training_run" in dir(tm)
    with pytest.raises(AttributeError):
        tm.not_a_thing  # noqa: B018


def test_log_never_raises_when_the_run_dir_cannot_be_created(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("x")
    monkeypatch.setenv(runtime.ENV_RUN_DIR, str(blocker / "run"))  # a dir under a regular file
    tm.log({"a": 1}, step=1)
    assert "could not" in capsys.readouterr().err


def test_log_keeps_huge_integers_exact(tmp_path: Path) -> None:
    tm.log({"count": 10**1000, "bad": float("inf")}, step=1)
    line = json.loads((tmp_path / "tamarind_run" / "metrics.jsonl").read_text().splitlines()[0])
    assert line["count"] == 10**1000
    assert line["bad"] is None


def test_checkpoint_never_raises_when_its_directory_cannot_be_created(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    blocker = tmp_path / "tamarind_run" / "file"
    blocker.parent.mkdir(parents=True)
    blocker.write_text("x")
    target = tm.checkpoint("file/sub", step=2)
    assert target == blocker / "sub"
    assert "could not create checkpoint directory" in capsys.readouterr().err


@pytest.mark.parametrize(
    "bad",
    [
        "../model",
        "/abs",
        "ckpt/.cache",
        "./",
        "a/../b",
        "..\\model",
        "C:/outside/model",
        "\\\\host\\share",
    ],
)
def test_artifact_paths_outside_the_run_are_refused(bad: str) -> None:
    from tamarind.finetune.spec import FinetuneSpecError, normalize_artifact

    with pytest.raises(FinetuneSpecError):
        normalize_artifact(bad)


def test_artifact_paths_are_canonical() -> None:
    from tamarind.finetune.spec import normalize_artifact

    assert normalize_artifact("checkpoints/./best/") == "checkpoints/best"
    assert normalize_artifact("checkpoints//best") == "checkpoints/best"


def test_explicit_step_and_time_win_over_same_named_metrics(tmp_path: Path) -> None:
    tm.log({"step": 99, "time": 0, "loss": 1.0}, step=3)
    line = json.loads((tmp_path / "tamarind_run" / "metrics.jsonl").read_text().splitlines()[0])
    assert line["step"] == 3
    assert line["time"] > 0
    assert line["loss"] == 1.0


def test_unserializable_records_are_reported_not_raised(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cyclic: dict[str, object] = {}
    cyclic["self"] = cyclic
    tm.log({"bad": cyclic}, step=1)
    tm.checkpoint(step=1, metrics={"bad": cyclic})
    assert capsys.readouterr().err.count("could not serialize") == 2


def test_local_overrides_respect_declared_options_and_bounds(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    @tm.training_run(
        hyperparameters={"rank": tm.Choice(8, [4, 8, 16]), "lr": tm.Float(1e-3, 1e-5, 1e-2)}
    )
    def main() -> None: ...

    monkeypatch.setenv("rank", "99")
    monkeypatch.setenv("lr", "0.5")
    assert tm.hyperparameters() == {"rank": 8, "lr": 1e-3}
    err = capsys.readouterr().err
    assert "not one of [4, 8, 16]" in err
    assert "above the maximum" in err
    monkeypatch.setenv("rank", "16")
    monkeypatch.setenv("lr", "0.005")
    assert tm.hyperparameters() == {"rank": 16, "lr": 0.005}


def test_an_exported_but_undelivered_file_falls_back_to_the_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The platform exports TAMARIND_HYPERPARAMETERS and every submitted setting as an env var. When the
    file never reaches the container (a runtime that did not carry it), the submitted values must still
    win over the decorator defaults — the run must not silently train with the defaults."""
    _declare()
    monkeypatch.setenv(runtime.ENV_HYPERPARAMETERS, str(tmp_path / "never-written.json"))
    monkeypatch.setenv("epochs", "7")
    monkeypatch.setenv("lr", "0.5")
    values = runtime.hyperparameters()
    assert values["epochs"] == 7 and values["lr"] == 0.5
    err = capsys.readouterr().err
    assert "falling back to the environment" in err
    assert "hyperparameters read from the environment: " in err and "epochs" in err
    assert "0.5" not in err and "=7" not in err  # names only: a string setting may hold a secret


def test_an_unreadable_file_also_falls_back_and_a_good_file_still_wins(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _declare()
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    monkeypatch.setenv(runtime.ENV_HYPERPARAMETERS, str(bad))
    monkeypatch.setenv("epochs", "7")
    assert runtime.hyperparameters()["epochs"] == 7
    good = tmp_path / "good.json"
    good.write_text(json.dumps({"epochs": 3}))
    monkeypatch.setenv(runtime.ENV_HYPERPARAMETERS, str(good))
    assert runtime.hyperparameters()["epochs"] == 3  # a delivered file still wins over the env var


# ---- each checkpoint its own directory; the SDK keeps the best and the latest ----


def _declare_objective(objective=("val/spearman", "max")):
    @tm.training_run(objective=objective)
    def main():
        return None

    return main


def _save(step, score, metric="val/spearman"):
    folder = tm.checkpoint(step=step, metrics={metric: score} if score is not None else None)
    (folder / "weights.pt").write_text(str(step))
    return folder


def _left(tmp_path: Path) -> list[str]:
    root = tmp_path / "tamarind_run" / "checkpoints"
    return sorted(p.name for p in root.iterdir()) if root.exists() else []


def test_the_best_the_previous_and_the_latest_are_kept(tmp_path: Path) -> None:
    _declare_objective()
    for step, score in ((1, 0.3), (2, 0.8), (3, 0.6), (4, 0.5)):
        _save(step, score)
    # 2 is the best, 4 the latest, 3 the previous one (kept until the next checkpoint starts).
    assert _left(tmp_path) == ["step-00000002", "step-00000003", "step-00000004"]
    _save(5, 0.4)
    assert _left(tmp_path) == ["step-00000002", "step-00000004", "step-00000005"]
    records = (tmp_path / "tamarind_run" / "checkpoints.jsonl").read_text().splitlines()
    assert len(records) == 5  # the record of every checkpoint stays


def test_a_new_best_replaces_the_old_one(tmp_path: Path) -> None:
    _declare_objective()
    for step, score in ((1, 0.3), (2, 0.8), (3, 0.9), (4, 0.1)):
        _save(step, score)
    assert _left(tmp_path) == ["step-00000003", "step-00000004"]  # 3 is best and previous


def test_a_min_objective_keeps_the_lowest(tmp_path: Path) -> None:
    _declare_objective(("val/loss", "min"))
    for step, score in ((1, 0.5), (2, 0.2), (3, 0.4), (4, 0.3)):
        _save(step, score, metric="val/loss")
    assert _left(tmp_path) == ["step-00000002", "step-00000003", "step-00000004"]


def test_without_an_objective_the_previous_and_the_latest_are_kept(tmp_path: Path) -> None:
    _declare_objective(None)
    for step in (1, 2, 3):
        _save(step, 0.5)
    assert _left(tmp_path) == ["step-00000002", "step-00000003"]


def test_a_checkpoint_without_the_objective_metric_is_never_the_best(tmp_path: Path) -> None:
    _declare_objective()
    _save(1, 0.7)
    for step in (2, 3, 4):
        _save(step, None)
    assert _left(tmp_path) == ["step-00000001", "step-00000003", "step-00000004"]


def test_a_failed_save_leaves_the_previous_checkpoint(tmp_path: Path) -> None:
    """checkpoint() runs before the save: if the save then fails, the last complete one survives."""
    _declare_objective(None)
    _save(1, None)
    tm.checkpoint(step=2)  # the script dies here, before writing into step 2
    assert (tmp_path / "tamarind_run" / "checkpoints" / "step-00000001" / "weights.pt").is_file()


def test_the_platforms_objective_works_without_a_decorator(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A hand-written finetune block has no decorator; the platform exports its objective."""
    monkeypatch.setenv(runtime.ENV_OBJECTIVE, '{"metric": "val/spearman", "mode": "max"}')
    for step, score in ((1, 0.9), (2, 0.1), (3, 0.2), (4, 0.3)):
        _save(step, score)
    assert "step-00000001" in _left(tmp_path)


def test_an_unreadable_objective_export_falls_back_to_the_decorator(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv(runtime.ENV_OBJECTIVE, "not json")
    _declare_objective()
    for step, score in ((1, 0.9), (2, 0.1), (3, 0.2), (4, 0.3)):
        _save(step, score)
    assert "step-00000001" in _left(tmp_path)


def test_a_symlink_at_a_checkpoint_name_is_never_followed_or_deleted(tmp_path: Path) -> None:
    _declare_objective(None)
    outside = tmp_path / "precious"
    outside.mkdir()
    (outside / "keep.txt").write_text("x")
    root = tmp_path / "tamarind_run" / "checkpoints"
    root.mkdir(parents=True)
    (root / "step-00000001").symlink_to(outside)
    first = tm.checkpoint(step=1)
    assert (
        first.resolve().parent == (tmp_path / "tamarind_run").resolve()
    )  # not the symlink's target
    assert first.name.startswith("checkpoint-")
    for step in (2, 3, 4):
        _save(step, None)
    assert (outside / "keep.txt").is_file()
    assert (root / "step-00000001").is_symlink()


def test_a_symlinked_checkpoint_root_is_never_written_through(tmp_path: Path) -> None:
    _declare_objective(None)
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    run = tmp_path / "tamarind_run"
    run.mkdir()
    (run / "checkpoints").symlink_to(outside)
    target = tm.checkpoint(step=1)
    assert outside not in target.resolve().parents
    assert target.resolve().parent == run.resolve()
    assert list(outside.iterdir()) == []


def test_a_directory_left_by_an_earlier_process_is_not_deleted(tmp_path: Path) -> None:
    _declare_objective(None)
    earlier = tmp_path / "tamarind_run" / "checkpoints" / "step-00000001"
    earlier.mkdir(parents=True)
    (earlier / "w").write_text("x")
    fresh = tm.checkpoint(step=1)  # same name, but this process did not create it
    assert fresh != earlier
    assert fresh.parent == earlier.parent
    assert fresh.name.startswith("step-00000001-")
    assert list(fresh.iterdir()) == []  # nothing of the earlier run's mixed in
    for step in (2, 3, 4):
        _save(step, None)
    assert (earlier / "w").is_file()


def test_a_directory_the_script_names_is_never_deleted(tmp_path: Path) -> None:
    _declare_objective()
    mine = tm.checkpoint("my_ckpt", step=1, metrics={"val/spearman": 0.9})
    (mine / "w").write_text("x")
    for step, score in ((2, 0.5), (3, 0.6), (4, 0.7)):
        _save(step, score)
    assert mine.is_dir()
    assert _left(tmp_path) == ["step-00000003", "step-00000004"]


def test_checkpoints_without_a_step_are_numbered(tmp_path: Path) -> None:
    _declare_objective(None)
    first = tm.checkpoint()
    second = tm.checkpoint()
    third = tm.checkpoint()
    assert [first.name, second.name, third.name] == ["ckpt-0000", "ckpt-0001", "ckpt-0002"]
    assert not first.exists()


def test_saving_one_step_twice_reuses_its_directory(tmp_path: Path) -> None:
    _declare_objective()
    _save(1, 0.9)
    again = _save(1, 0.9)
    assert again.is_dir()
    assert _left(tmp_path) == ["step-00000001"]


def test_a_step_saved_again_is_scored_on_its_new_metrics(tmp_path: Path) -> None:
    _declare_objective()
    _save(1, 0.9)
    _save(1, 0.1)  # the same directory, now holding a worse model
    _save(2, 0.5)
    _save(3, 0.4)
    assert _left(tmp_path) == ["step-00000002", "step-00000003"]


def test_an_unrecorded_checkpoint_never_prunes_a_recorded_one(tmp_path: Path) -> None:
    """A record that cannot be written is invisible to registration, so it must not count as best."""
    _declare_objective()
    _save(1, 0.9)
    cyclic: dict = {"val/spearman": 1.0}
    cyclic["self"] = cyclic
    folder = tm.checkpoint(step=2, metrics=cyclic)
    (folder / "weights.pt").write_text("2")
    _save(3, 0.5)
    _save(4, 0.4)
    assert "step-00000001" in _left(tmp_path)


def test_a_caught_failed_save_does_not_push_out_the_last_good_checkpoint(tmp_path: Path) -> None:
    """The script catches a failed save and carries on: the empty directory is neither the
    previous nor the best checkpoint, so the last one with weights survives."""
    _declare_objective(None)
    _save(1, None)
    tm.checkpoint(step=2)  # model.save() raised; the loop caught it and went on
    tm.checkpoint(step=3)  # this save fails too
    assert (tmp_path / "tamarind_run" / "checkpoints" / "step-00000001" / "weights.pt").is_file()


def test_an_empty_directory_is_never_the_best(tmp_path: Path) -> None:
    _declare_objective()
    _save(1, 0.5)
    tm.checkpoint(step=2, metrics={"val/spearman": 0.99})  # recorded, never saved into
    _save(3, 0.4)
    _save(4, 0.3)
    assert "step-00000001" in _left(tmp_path)


def test_a_directory_that_could_not_be_created_is_not_enrolled(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _declare_objective()
    _save(1, 0.5)
    real_mkdir = Path.mkdir

    def failing_mkdir(self, *args, **kwargs):
        if self.name == "step-00000002":
            raise OSError("no space left on device")
        return real_mkdir(self, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", failing_mkdir)
    tm.checkpoint(step=2, metrics={"val/spearman": 0.99})
    monkeypatch.setattr(Path, "mkdir", real_mkdir)
    assert all(path.name != "step-00000002" for path, _ in runtime._managed)


# ---- several processes, one per GPU ----

# Each is (RANK, LOCAL_RANK) as a launcher might leave them; None is unset.
_MAIN = [
    (None, None),  # one process, no launcher
    ("0", None),
    ("0", "0"),
    (None, "0"),
    ("0", "1"),  # RANK decides when both are set
    ("", "0"),  # an empty RANK is no RANK
    ("zero", None),  # not a whole number: never silence the run for it
    ("1.5", None),
    (None, "abc"),
    ("-1", None),  # some scripts' "not distributed"
    (None, "-1"),
]
_NOT_MAIN = [
    ("1", None),
    ("3", "3"),
    (None, "1"),
    ("1", "0"),  # the first process of a second machine: not the run's rank 0
    ("", "2"),
    (" 2 ", None),
]


def _set_ranks(monkeypatch: pytest.MonkeyPatch, rank: str | None, local_rank: str | None) -> None:
    for name, value in ((runtime.ENV_RANK, rank), (runtime.ENV_LOCAL_RANK, local_rank)):
        if value is not None:
            monkeypatch.setenv(name, value)


@pytest.fixture
def scratch_root(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Where a scratch checkpoint directory lands in a test, instead of the machine's temp dir."""
    root = tmp_path / "machine-tmp"
    root.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(root))
    return root


@pytest.mark.parametrize(("rank", "local_rank"), _MAIN)
def test_the_main_process_logs_and_checkpoints(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, rank: str | None, local_rank: str | None
) -> None:
    _set_ranks(monkeypatch, rank, local_rank)
    assert runtime._is_main_process()
    tm.log({"train/loss": 0.5}, step=1)
    target = tm.checkpoint(step=1, metrics={"val/loss": 0.2})
    run = tmp_path / "tamarind_run"
    assert json.loads((run / "metrics.jsonl").read_text())["train/loss"] == 0.5
    assert target == run / "checkpoints" / "step-00000001"
    assert json.loads((run / "checkpoints.jsonl").read_text())["path"] == str(target)


def _recorded_base_models(run: Path) -> list[str]:
    lines = (run / "model.jsonl").read_text().splitlines()
    return [json.loads(line)["baseModel"] for line in lines if line.strip()]


def test_base_model_is_recorded_for_the_model_row(tmp_path: Path) -> None:
    tm.base_model("facebook/esm2_t33_650M_UR50D")
    run = tmp_path / "tamarind_run"
    record = json.loads((run / "model.jsonl").read_text())
    assert record["baseModel"] == "facebook/esm2_t33_650M_UR50D"
    assert record["time"] > 0


def test_base_model_is_cleaned_and_a_later_call_is_the_one_that_counts(tmp_path: Path) -> None:
    tm.base_model("  facebook/esm2_t6_8M_UR50D\n")
    tm.base_model("x" * (runtime.MAX_BASE_MODEL_LENGTH + 50))
    recorded = _recorded_base_models(tmp_path / "tamarind_run")
    # Surrounding space is dropped and a long name is cut, both calls are kept in order, and the
    # platform takes the last: a run that resolves its base model late is not misreported.
    assert recorded == ["facebook/esm2_t6_8M_UR50D", "x" * runtime.MAX_BASE_MODEL_LENGTH]


@pytest.mark.parametrize("name", ["", "   ", "\u200b", None, 0])
def test_a_base_model_with_no_name_is_not_recorded(tmp_path: Path, name: object) -> None:
    # Including the values a script reaches here by accident: an unset setting, or a falsy one.
    tm.base_model(name)  # type: ignore[arg-type]
    assert not (tmp_path / "tamarind_run" / "model.jsonl").exists()


@pytest.mark.parametrize(("rank", "local_rank"), _NOT_MAIN)
def test_another_rank_does_not_record_a_base_model(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, rank: str | None, local_rank: str | None
) -> None:
    _set_ranks(monkeypatch, rank, local_rank)
    tm.base_model("facebook/esm2_t33_650M_UR50D")
    assert not (tmp_path / "tamarind_run").exists()


@pytest.mark.parametrize(("rank", "local_rank"), _NOT_MAIN)
def test_another_rank_does_not_log(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, rank: str | None, local_rank: str | None
) -> None:
    _set_ranks(monkeypatch, rank, local_rank)
    assert not runtime._is_main_process()
    tm.log({"train/loss": 0.5}, step=1)
    tm.log({"test/loss": 0.4})
    # Not even the run directory: this process has nothing of the run's to write.
    assert not (tmp_path / "tamarind_run").exists()


def test_a_hyperparameter_named_like_a_rank_variable_is_not_a_rank(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # The platform and a local shell both pass a hyperparameter as a variable of its own name.
    @tm.training_run(hyperparameters={"RANK": tm.Int(8), "rank": tm.Int(8)})
    def main():
        return None

    monkeypatch.setenv(runtime.ENV_RANK, "8")
    assert runtime._is_main_process()
    tm.log({"train/loss": 0.5}, step=1)
    assert (tmp_path / "tamarind_run" / "metrics.jsonl").exists()
    # The launcher's other variable still tells the processes apart.
    monkeypatch.setenv(runtime.ENV_LOCAL_RANK, "1")
    assert not runtime._is_main_process()


def test_on_windows_a_lower_case_rank_hyperparameter_is_not_a_rank(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    @tm.training_run(hyperparameters={"rank": tm.Int(8)})
    def main():
        return None

    # What Windows does with `set rank=8`: the one variable answers to both spellings.
    monkeypatch.setenv(runtime.ENV_RANK, "8")
    monkeypatch.setattr(runtime, "_ENV_NAMES_IGNORE_CASE", True)
    assert runtime._is_main_process()
    # Where names keep their case, `rank` is another variable and RANK is the launcher's.
    monkeypatch.setattr(runtime, "_ENV_NAMES_IGNORE_CASE", False)
    assert not runtime._is_main_process()


def test_another_rank_does_not_log_to_the_platform_metrics_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    target = tmp_path / "m.jsonl"
    monkeypatch.setenv(runtime.ENV_METRICS_FILE, str(target))
    monkeypatch.setenv(runtime.ENV_RANK, "1")
    tm.log({"a": 1})
    assert not target.exists()
    monkeypatch.setenv(runtime.ENV_RANK, "0")
    tm.log({"a": 1})
    assert len(target.read_text().splitlines()) == 1


@pytest.mark.parametrize(("rank", "local_rank"), _NOT_MAIN)
def test_another_rank_gets_a_scratch_checkpoint_directory_and_records_nothing(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    scratch_root: Path,
    capsys: pytest.CaptureFixture[str],
    rank: str | None,
    local_rank: str | None,
) -> None:
    _declare_objective()
    _set_ranks(monkeypatch, rank, local_rank)
    first = tm.checkpoint(step=1, metrics={"val/spearman": 0.3})
    # A script that saves from every rank must not crash, so the directory is there to save into.
    assert first.is_dir()
    (first / "weights.pt").write_text("1")
    assert first.parent == scratch_root
    # One directory for the process, so unguarded saves cost one checkpoint's disk and no more.
    assert tm.checkpoint(step=2, metrics={"val/spearman": 0.9}) == first
    assert tm.checkpoint() == first
    assert runtime._managed == []
    assert not (tmp_path / "tamarind_run").exists()
    assert capsys.readouterr().err.count("not rank 0") == 1  # said once, not per checkpoint


def test_another_rank_never_touches_rank_zeros_checkpoints(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, scratch_root: Path
) -> None:
    # One process stands in for both ranks: what rank 0 created and enrolled must survive any
    # number of checkpoints "from" rank 1, which would otherwise prune them as its own.
    _declare_objective()
    for step, score in ((1, 0.3), (2, 0.8), (3, 0.6)):
        _save(step, score)
    records = tmp_path / "tamarind_run" / "checkpoints.jsonl"
    before = (_left(tmp_path), records.read_text(), list(runtime._managed))
    monkeypatch.setenv(runtime.ENV_RANK, "1")
    for step, score in ((4, 0.5), (5, 0.4), (6, 0.99)):
        _save(step, score)
    assert (_left(tmp_path), records.read_text(), list(runtime._managed)) == before


def test_another_rank_gets_the_named_path_but_does_not_record_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, scratch_root: Path
) -> None:
    monkeypatch.setenv(runtime.ENV_RANK, "2")
    target = tm.checkpoint("epoch_2", step=2, metrics={"val/loss": 0.2})
    # The same place rank 0 resolves it to, so every process agrees where "epoch_2" is.
    assert target == tmp_path / "tamarind_run" / "epoch_2"
    assert target.is_dir()
    assert not (tmp_path / "tamarind_run" / "checkpoints.jsonl").exists()
    assert list(scratch_root.iterdir()) == []


def test_another_rank_never_raises_when_no_scratch_directory_can_be_made(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(runtime.ENV_RANK, "1")
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "missing"))
    assert tm.checkpoint(step=1) == Path(runtime.CHECKPOINTS_DIRNAME)
    assert "could not resolve the checkpoint directory" in capsys.readouterr().err
    assert not (tmp_path / "tamarind_run").exists()


# ---- plots ----


def test_plots_go_on_the_block() -> None:
    plots = [
        {"type": "curve", "metric": "val/spearman"},
        {"type": "distribution", "metric": "val/spearman"},
        {"type": "scatter", "metric": "val/spearman", "x": "lr"},
    ]

    @tm.training_run(hyperparameters={"lr": tm.Float(1e-4)}, plots=plots)
    def main():
        return None

    assert decorators.registered("training_run")["block"]["plots"] == plots


@pytest.mark.parametrize(
    ("plots", "message"),
    [
        ("curve", "must be a list"),
        ([{"type": "pie", "metric": "m"}], "type must be one of"),
        ([{"type": "curve"}], "metric must name"),
        (
            [{"type": "scatter", "metric": "m", "x": "nope"}],
            "x must name one of the hyperparameters",
        ),
        ([{"type": "curve", "metric": "m", "x": "lr"}], "only a scatter plot takes an x"),
        ([{"type": "curve", "metric": "m", "color": "red"}], "unknown keys"),
        ([{"type": "curve", "metric": "m"}] * 13, "at most 12"),
    ],
)
def test_bad_plots_fail_at_decoration(plots, message) -> None:
    with pytest.raises(FinetuneSpecError, match=message):
        tm.training_run(hyperparameters={"lr": tm.Float(1e-4)}, plots=plots)


def test_a_hyperparameter_carries_its_form_conditions_tabs_and_option_labels() -> None:
    """The keys the website's form reads (website#8567): shown only when another setting holds a value,
    options drawn as tabs, and a label and sentence per option. The values still arrive as declared."""
    lora = [{"otherSettingName": "mode", "otherSettingValue": "LoRA", "checkType": "equals"}]
    mode = tm.Choice(
        "LoRA", ["LoRA", "Full"], style="tabs", options_descr={"LoRA": {"displayName": "LoRA", "descr": "Light."}}
    )
    rank = tm.Int(8, 1, conditionals=lora)
    assert mode == {
        "type": "string", "default": "LoRA", "options": ["LoRA", "Full"], "style": "tabs",
        "optionsDescr": {"LoRA": {"displayName": "LoRA", "descr": "Light."}},
    }
    assert rank == {"type": "int", "default": 8, "min": 1, "conditionals": lora}
    assert tm.Float(0.1, conditionals=lora)["conditionals"] == lora
    assert tm.Str("x", conditionals=lora)["conditionals"] == lora
    assert tm.Bool(True, conditionals=lora)["conditionals"] == lora

    @tm.training_run(hyperparameters={"mode": mode, "rank": rank})
    def main() -> None: ...

    assert tm.hyperparameters() == {"mode": "LoRA", "rank": 8}


@pytest.mark.parametrize("conditionals", [{"otherSettingName": "mode"}, "mode", ["mode"]])
def test_conditionals_must_be_a_list_of_conditions(conditionals: object) -> None:
    with pytest.raises(FinetuneSpecError, match="conditionals must be a list"):
        tm.Int(8, conditionals=conditionals)  # type: ignore[arg-type]


# --- Resuming a retried attempt (tm.resume_dir / tm.latest_checkpoint) ---


def test_a_fresh_run_has_nothing_to_resume(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv(runtime.ENV_RESUME_DIR, raising=False)
    assert tm.resume_dir() is None
    assert tm.latest_checkpoint() is None


def _restored(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, names: list[str]) -> Path:
    monkeypatch.setenv(runtime.ENV_RUN_DIR, str(tmp_path / "out"))
    root = tmp_path / "out" / "checkpoints"
    for name in names:
        (root / name).mkdir(parents=True)
        (root / name / "w.bin").write_bytes(b"x")
    monkeypatch.setenv(runtime.ENV_RESUME_DIR, str(root))
    return root


def test_latest_checkpoint_follows_the_restored_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    root = _restored(tmp_path, monkeypatch, ["step-00000062", "step-00000189"])
    records = [
        {"path": "/app/out/checkpoints/step-00000062", "step": 62},
        {"path": "/app/out/checkpoints/step-00000189", "step": 189},
        {"path": "/app/out/checkpoints/step-00000300", "step": 300},  # saved last, not restored
    ]
    (tmp_path / "out" / "checkpoints.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in records)
    )
    assert tm.resume_dir() == root
    assert tm.latest_checkpoint() == root / "step-00000189"


def test_latest_checkpoint_without_records_takes_the_highest_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    root = _restored(tmp_path, monkeypatch, ["epoch_1_step_62", "epoch_3_step_189", "notes"])
    (root / "empty-step-999").mkdir()
    assert tm.latest_checkpoint() == root / "epoch_3_step_189"


def test_a_missing_resume_dir_is_none(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv(runtime.ENV_RESUME_DIR, str(tmp_path / "nowhere"))
    assert tm.resume_dir() is None
    assert tm.latest_checkpoint() is None


def test_latest_checkpoint_never_compares_a_step_with_a_timestamp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """tm.checkpoint() then tm.checkpoint(step=100): the stepped one is newer, though 100 < any timestamp."""
    root = _restored(tmp_path, monkeypatch, ["ckpt-0000", "step-00000100"])
    records = [
        {"time": 1_800_000_000.0, "path": "/app/out/checkpoints/ckpt-0000"},
        {"time": 1_800_000_060.0, "path": "/app/out/checkpoints/step-00000100", "step": 100},
    ]
    (tmp_path / "out" / "checkpoints.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in records)
    )
    assert tm.latest_checkpoint() == root / "step-00000100"

    # And the other way round: a stepped save followed by an unstepped one.
    (tmp_path / "out" / "checkpoints.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in reversed(records))
    )
    assert tm.latest_checkpoint() == root / "ckpt-0000"


# ---- training timeout ----


def test_old_timeout_hours_goes_on_the_block_as_training_timeout_hours() -> None:
    @tm.training_run(timeout_hours=12)
    def main():
        return None

    block = decorators.registered("training_run")["block"]
    assert block["trainingTimeoutHours"] == 12
    assert "timeoutHours" not in block


def test_training_timeout_hours_goes_on_the_block() -> None:
    @tm.training_run(training_timeout_hours=6.5)
    def main():
        return None

    block = decorators.registered("training_run")["block"]
    assert block["trainingTimeoutHours"] == 6.5
    assert "timeoutHours" not in block


def test_training_timeout_hours_and_its_old_name_may_agree() -> None:
    @tm.training_run(training_timeout_hours=12, timeout_hours=12)
    def main():
        return None

    assert decorators.registered("training_run")["block"]["trainingTimeoutHours"] == 12


def test_training_timeout_hours_and_its_old_name_must_not_differ() -> None:
    with pytest.raises(FinetuneSpecError) as excinfo:
        tm.training_run(training_timeout_hours=12, timeout_hours=6)
    message = str(excinfo.value)
    assert "training_timeout_hours" in message
    assert "timeout_hours is the old name, still accepted" in message


def test_no_training_timeout_leaves_the_key_off_the_block() -> None:
    @tm.training_run()
    def main():
        return None

    assert "trainingTimeoutHours" not in decorators.registered("training_run")["block"]


@pytest.mark.parametrize("kwarg", ["training_timeout_hours", "timeout_hours"])
def test_a_training_timeout_must_be_a_number(kwarg: str) -> None:
    with pytest.raises(FinetuneSpecError, match=f"{kwarg} must be a number"):
        tm.training_run(**{kwarg: "12"})  # type: ignore[arg-type]
