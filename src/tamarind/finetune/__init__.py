"""Train your own model on Tamarind: ``import tamarind as tm``.

Decorate the parts of a training script the platform needs to find, keep the rest however you
like, and deploy the folder as a custom tool. See ``docs/finetune.md``.

    import tamarind as tm

    @tm.training_run(gpu="A100", training_timeout_hours=12,
                     hyperparameters={"lr": tm.Float(1e-4, 1e-6, 1e-2), "epochs": tm.Int(10)},
                     objective=("val/spearman", "max"))
    def main():
        cfg = tm.hyperparameters()
        for step, loss in train(lr=cfg["lr"], epochs=cfg["epochs"]):
            tm.log({"train/loss": loss}, step=step)
        tm.checkpoint(metrics=tm.evaluate(preds, truths))

    @tm.predictor(gpu="L4", inputs={"sequence": "sequence"}, outputs={"affinity": "number"})
    class Model:
        def load(self, artifact_dir): ...
        def predict(self, inputs): ...

    @tm.evaluator(metrics={"spearman": "max"})
    def score(predictions, truths): ...
"""

from tamarind.finetune.datasets import log_dataset
from tamarind.finetune.decorators import evaluator, predictor, splitter, training_run
from tamarind.finetune.predict import is_predicting
from tamarind.finetune.runtime import (
    artifact_dir,
    base_model,
    checkpoint,
    evaluate,
    hyperparameters,
    is_platform,
    latest_checkpoint,
    log,
    resume_dir,
    run_dir,
)
from tamarind.finetune.spec import Bool, Choice, FinetuneSpecError, Float, Int, Str

__all__ = [
    "Bool",
    "Choice",
    "FinetuneSpecError",
    "Float",
    "Int",
    "Str",
    "artifact_dir",
    "base_model",
    "checkpoint",
    "evaluate",
    "evaluator",
    "hyperparameters",
    "is_platform",
    "is_predicting",
    "latest_checkpoint",
    "log",
    "log_dataset",
    "predictor",
    "resume_dir",
    "run_dir",
    "splitter",
    "training_run",
]
