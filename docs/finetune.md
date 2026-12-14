# Train your own model on Tamarind

A training script becomes a Tamarind tool by adding a few decorators and deploying the folder
as a custom tool. The platform runs the script on the GPU you ask for, injects the
hyperparameters you declare, records what you log, and keeps the trained model as a versioned
tool you can run, put in a pipeline, or benchmark against Tamarind's own models.

You keep the training loop. Nothing here owns your data loader, your loss, or your framework.

## The script

```python
import tamarind as tm

@tm.training_run(
    gpu="A100",
    training_timeout_hours=12,
    hyperparameters={
        "lr": tm.Float(1e-4, 1e-6, 1e-2),
        "epochs": tm.Int(10),
        "rank": tm.Choice(8, [4, 8, 16, 32]),
    },
    objective=("val/spearman", "max"),
    artifact="checkpoints/best",
)
def main():
    hp = tm.hyperparameters()                     # {"lr": ..., "epochs": ..., "rank": ...}
    model = build(rank=hp["rank"])
    for step, batch in enumerate(loader):
        loss = train_step(model, batch, lr=hp["lr"])
        tm.log({"train/loss": loss}, step=step)
        if step % 500 == 0:
            metrics = tm.evaluate(model.predict(val_x), val_y)
            tm.log(metrics, step=step)
            save(model, tm.checkpoint(step=step, metrics=metrics))

@tm.predictor(gpu="L4", inputs={"sequence": "sequence"}, outputs={"affinity": "number"})
class BindingModel:
    def load(self, artifact_dir): ...
    def predict(self, inputs): ...
    def embed(self, inputs): ...                   # optional: powers feature extraction

@tm.evaluator(metrics={"spearman": "max", "mae": "min"})
def score(predictions, truths):
    return {"spearman": ..., "mae": ...}

if __name__ == "__main__":
    main()
```

| Decorator | On | What the platform does with it |
|---|---|---|
| `@tm.training_run` | the function to invoke | Schedules the run with `gpu`/`gpu_count`/`memory`/`cpu`, caps each training run at `training_timeout_hours`, offers each hyperparameter as a submit setting and a sweep axis, registers the best checkpoint by `objective` as the model (or the `artifact` directory when the run saved no checkpoints) |
| `@tm.predictor` | a class with `load()` and `predict()` | Serves the artifact as a tool with the declared `inputs` and `outputs`; `embed()` is optional |
| `@tm.evaluator` | `score(predictions, truths)` | The same scoring for validation during training and for benchmarks |
| `@tm.splitter` | `split(dataset)` | A custom train/validation split. Calling it records the datasets it produced (see Datasets) |

`training_timeout_hours` (`trainingTimeoutHours` in the block) caps training runs only. A
prediction job that serves a trained model is capped by config.json `maxRuntimeSeconds`, like any
other job of the tool. `timeout_hours` (`timeoutHours`) is the old name and is still accepted;
giving both is fine when they agree, and refused when they differ.

`memory` must be one of the platform's sizes: 8Gi, 12Gi, 24Gi, 32Gi, 48Gi, 64Gi, 90Gi, 96Gi, 128Gi,
180Gi, 192Gi, 256Gi, 384Gi or 448Gi. `cpu` and `memory` go up to 8 cores and 180Gi, except with no GPU
(56 cores, 448Gi) and with `gpu="L4"` (56 cores, 192Gi). A run above 8 cores or 180Gi is billed as the
machine it needs.
`gpu_count` asks for several GPUs of the one `gpu` type for each training run: 1 (the default) or
4, with `gpu="L40S"`, `gpu="A100"` or `gpu="H100"` only (see Training on several GPUs).
Every decorator argument must be a literal: a number, string, bool, list, tuple or dict of
those, or `tm.Float` / `tm.Int` / `tm.Str` / `tm.Bool` / `tm.Choice` with literal arguments.
Each helper also takes `conditionals=`, which shows the setting in the submit form only when another
input or hyperparameter holds a value, as an input's `conditionals` do in config.json:
`tm.Int(8, 1, conditionals=[{"otherSettingName": "mode", "otherSettingValue": "LoRA", "checkType": "equals"}])`.
`tm.Choice` also takes `style="tabs"` (draw the options as tabs) and `options_descr=` (per option, keyed as
the form shows it, a `displayName` and a `descr`).
The platform's build reads the folder without importing it (the block is needed before the
image that holds your dependencies exists), so `gpu=os.environ["GPU"]` fails the build with the
file and line.

## At run time

| Call | Does |
|---|---|
| `tm.hyperparameters()` | The chosen values, typed. On the platform, from the run's file; locally, the declared defaults with environment-variable overrides (`epochs=3 python train.py`) |
| `tm.log({...}, step=n)` | Appends a JSON line to the run's metrics file. Never raises; non-finite numbers become null. Without `step` (final test scores, logged once at the end) the line is the run's summary: the app lists it under final metrics, not as a point on a curve. On several GPUs, rank 0 only |
| `tm.checkpoint(path=None, step=, metrics=)` | Returns a new directory to save this checkpoint into (`checkpoints/step-00000412`) and records its step and metrics. See Checkpoints. On several GPUs, rank 0 only |
| `tm.log_dataset(rows, role="validation", name=, key=)` | Records which rows the run trained, validated or tested on: a fingerprint, a row count and a name, never the rows. See Datasets. On several GPUs, rank 0 only |
| `tm.base_model("facebook/esm2_t33_650M_UR50D")` | Records which pretrained model the run finetuned from, for the trained model's "Base model" column. See Base model. On several GPUs, rank 0 only |
| `tm.evaluate(predictions, truths)` | Calls your `@tm.evaluator` |
| `tm.latest_checkpoint()` / `tm.resume_dir()` | On a retried attempt, the checkpoint (and the directory) the platform restored from the attempt before; `None` on a fresh run. See Resuming after a lost machine |
| `tm.artifact_dir()` / `tm.run_dir()` | Where the model and the run's outputs go (`/app/out/...` on the platform, `./tamarind_run/...` locally) |
| `tm.is_platform()` | True inside a Tamarind run |
| `tm.is_predicting()` | True when the run serves a trained model instead of training one (see Prediction mode) |

The platform sets `TAMARIND_RUN_DIR`, `TAMARIND_HYPERPARAMETERS` (a JSON file),
`TAMARIND_METRICS_FILE` and `TAMARIND_ARTIFACT_DIR` (the directory the run's `artifact` names,
which `tm.artifact_dir()` returns, so a hand-written block works without decorators). Off the platform the SDK only writes local files, so the same script
runs on a laptop unchanged.

## Checkpoints

Save the model through `tm.checkpoint` each time you validate, passing the metrics you scored it on:

```python
metrics = {"val/spearman": rho}
tm.log(metrics, step=step)
model.save(tm.checkpoint(step=step, metrics=metrics))
```

- Each call returns a new directory, `checkpoints/step-00000412` under the run (`checkpoints/ckpt-0003` without a `step`). Save that checkpoint's weights into it.
- The SDK deletes its earlier checkpoint directories as the run goes, keeping the best so far by the `objective` (scored on the `metrics` you passed), the previous one, and the new one. The previous one stays until the next checkpoint starts, so a save that fails part-way never leaves the run without a complete checkpoint. With no `objective`, the previous and the latest are kept. The record of every checkpoint stays in `checkpoints.jsonl`.
- The objective comes from `@tm.training_run`, or on the platform from `TAMARIND_OBJECTIVE`, which it sets from the tool's `finetune` block, so a hand-written block works the same.
- Only directories the SDK created in this run are ever deleted. A checkpoint name that is a symlink, or a directory left by an earlier run (a second local run, a restarted job), is never written into or deleted: the checkpoint gets a fresh directory beside it.
- When the run ends, the platform registers the best checkpoint as the model. Its `metrics` and `bestStep` are the values logged at that checkpoint's step, so the model is labelled with the numbers of the weights it holds. With no `objective`, or no checkpoint that recorded its metric, the latest checkpoint is the model.
- A run that saved no checkpoints registers the `artifact` directory (`tm.artifact_dir()`), as before.
- A `path` you pass (`tm.checkpoint("epoch_3", ...)`) is used as given and never deleted; it is still a candidate for the model.

Training past the best checkpoint is normal: you only know a checkpoint was the best once later ones fail to beat it. The latest checkpoint is kept for resuming or training longer.

### Resuming after a lost machine

When a run's machine is lost (a node failure or an eviction), the platform retries it. While the run goes,
the platform uploads each checkpoint directory once it is complete (never one still being written), and
before the retry starts it restores the latest complete one into the run's `checkpoints/` directory, with
`checkpoints.jsonl` trimmed to what was restored. Load it to continue where the run stopped:

```python
start = tm.latest_checkpoint()   # None on a fresh run
if start is not None:
    model.load(start)
```

`tm.resume_dir()` is the restored `checkpoints/` directory (`TAMARIND_RESUME_DIR`), for a framework that
resumes from a checkpoint directory on its own. Save a checkpoint by writing into a new directory and
leaving it alone afterwards: the platform treats a directory that changed in the last 30 seconds, or one
named `*.incomplete` / beside a `<name>.incomplete` marker, as unfinished and does not upload it.

## Base model

A model's page and the models table name the pretrained model it started from, so someone comparing
two models can see what each began from. The platform cannot work that out from the run: the
starting weights are baked into your image and the choice is usually a hyperparameter. So the run
says it:

```python
cfg = tm.hyperparameters()
tm.base_model(cfg["esmModel"])        # the one this run chose
tm.base_model("chemprop-dmpnn")       # or the architecture, for a tool that always trains one
```

- Call it once, anywhere in the run. A later call replaces the earlier one, so a run that only
  resolves its base model part-way through can record it then.
- Pass the name the run actually used, as its source spells it: a Hugging Face repo
  (`facebook/esm2_t33_650M_UR50D`), a released checkpoint (`SaProt_650M_AF2`), or the architecture
  when the tool trains one from scratch.
- Recorded as one line in `model.jsonl`. A name over 200 characters is cut.
- Nothing is recorded for a value that is not a string: a hyperparameter that was never set arrives
  as `None`, and a model labelled "None" would be worse than one labelled with nothing. The run says
  so on stderr and carries on.
- A run that never calls it registers a model with no base model, which is what every custom tool
  did before this call existed. Nothing fails.

## Datasets

Two runs can only be ranked against each other when they were scored on the same rows. The
platform cannot tell that from a run's inputs: a split seed or a validation fraction is a
hyperparameter like any other. So the run says which rows it used:

```python
train, val = split(df)
tm.log_dataset(train, role="train")
tm.log_dataset(val, role="validation", name="fold 3")
```

- `role` is `"train"`, `"validation"` or `"test"`. A later call with the same role replaces the
  earlier one.
- What is recorded is one line in `datasets.jsonl`: a fingerprint of the rows, how many there
  are, and the `name`. The rows are never written and never leave the run.
- The fingerprint does not depend on row order, so shuffling a set does not change it. It does
  depend on every value of every row, and on how often a row occurs.
- `rows` is a pandas DataFrame (its index is left out), a list or array of rows, a dict of
  equal-length columns, any dataset with `len()` and integer indexing (a torch or Hugging Face
  `Dataset`), or the path of a file, whose lines are then its rows.
- `key="sequence"` (or a list of columns: `key=["sequence", "chain"]`; a tuple is one label, as
  a pandas MultiIndex column is) fingerprints only the columns that identify a row,
  for a large set or one whose other columns are recomputed each run. Every row must have the
  key: a misspelt or missing column, or an empty list, is an error, and the set is then not
  recorded.
- Rows are read one at a time, so a large set is never held in memory twice.
- It never raises. A dataset it cannot read is noted on stderr and the run goes on unreported.
  An iterator or generator is one of those: reading it would use it up, so it is left alone.
  Pass a list.

With `@tm.splitter` there is nothing to call:

```python
@tm.splitter
def split(dataset):
    train_index, val_index = ...        # row positions into `dataset`
    return train_index, val_index       # or (train, validation, test)

train_index, val_index = split(df)      # records the train and validation sets
```

Each part may be a list of row positions (for a DataFrame, positions as `.iloc` takes them, not
index labels), a boolean mask, or the rows themselves. Positions refer to the function's first
parameter, however it is passed, and may come as a list, tuple, set, range, numpy array or
tensor. A part made only of whole numbers is always read as positions, so a dataset whose rows
are themselves whole numbers should be recorded with `tm.log_dataset`. The result is returned
unchanged.

On an experiment's page, runs that reported the same validation set are ranked together, and
runs that reported different ones (the folds of a cross-validation, say) are kept apart or
averaged as a group. A run that reports nothing still works: it is compared by its inputs, and
the page says so.

## Training on several GPUs

`gpu_count` gives each training run several GPUs of the tool's one type:

```python
@tm.training_run(gpu="A100", gpu_count=4, training_timeout_hours=12, objective=("val/spearman", "max"))
def main(): ...
```

- The count is 1 (the default) or 4, and the type is `L40S`, `A100` or `H100`. The platform refuses
  anything else. A tool has one GPU type, so a run never mixes types.
- The run is billed per GPU: an hour on 4 GPUs is billed as 4 GPU hours.
- `@tm.predictor` takes no count. A prediction always runs on one GPU.

The platform gives the run its GPUs and starts `run.sh` once. Starting one process per GPU is up
to you, for example with torchrun and `DistributedDataParallel`:

```sh
if [ "$TAMARIND_MODE" = "predict" ]; then
    python train.py                          # a prediction is one process on one GPU
else
    torchrun --nproc_per_node=4 train.py     # one training process per GPU
fi
```

Every one of those processes runs your whole script, so the SDK writes the run's records from
one of them only:

- `tm.log`, `tm.checkpoint`, `tm.log_dataset`, `tm.base_model` and a `@tm.splitter`'s record write from rank 0. In
  any other process they write nothing, so a metric is recorded once and not once per GPU. The
  splitter still returns its split in every process.
- Save the model from rank 0. In another process `tm.checkpoint()` returns a scratch directory
  outside the run, the same one on every call: a save into it succeeds, and is neither recorded
  nor uploaded. A `path` you pass is returned as on rank 0, with nothing recorded.
- `tm.hyperparameters()`, `tm.run_dir()` and `tm.artifact_dir()` answer the same in every process.
- The SDK reads the rank from the `RANK` environment variable torchrun gives each process
  (`LOCAL_RANK` when there is no `RANK`). If you start the processes another way, set `RANK` in
  each, or call these helpers from your rank 0 only. A process with neither variable, or with a
  value that is not a whole number, writes as a single-process run does.
- Do not name a hyperparameter `RANK` or `LOCAL_RANK`. A hyperparameter is also passed as an
  environment variable of its own name, and its value would be read as the rank. The SDK skips
  a variable named after a hyperparameter declared in `@tm.training_run`, so `rank` is safe (also
  on Windows, where `rank` and `RANK` are one variable). A block written by hand has no such check.

## Watching runs

Every run of your tool shows up in the app under **Finetuning › Experiments**, grouped by training tool.

- **While a run trains:** its `metrics.jsonl` and `checkpoints.jsonl` are uploaded about every
  30 seconds, so its curves update live on the experiment page and on the run's own page.
- **When a run ends:** its best checkpoint is registered as a model, labelled with the metrics
  logged at that checkpoint.
- **Comparing runs:** runs are compared at their best checkpoint. A distribution shows a
  metric's spread across runs, and a scatter shows a hyperparameter against a metric.

The run with the best score is marked **suggested to publish**. Publishing a model, which makes
it available to your organization, is still up to you, from the model's page. You might pick a
different run after further evaluation.

### Plots

Pass `plots` to choose the plots your tool's runs open with:

```python
@tm.training_run(
    hyperparameters={"lr": tm.Float(1e-4), "rank": tm.Int(16)},
    objective=("val/spearman", "max"),
    plots=[
        {"type": "curve", "metric": "val/spearman"},                # over the run's steps
        {"type": "distribution", "metric": "val/spearman"},         # best-checkpoint values across runs
        {"type": "scatter", "metric": "val/spearman", "x": "lr"},   # a hyperparameter against the metric
    ],
)
```

The rules:
- **At most 12 plots.**
- **`metric`** is a name you log with `tm.log`.
- **A scatter's `x`** must be one of your hyperparameters.

Without `plots`, a tool opens with the objective's curve and distribution, plus a scatter on the
first hyperparameter. Each viewer can still add, remove and reorder plots for themselves.

## Prediction mode

A trained model is served by the `@tm.predictor` class, in the same image and through the same
`run.sh` as training. When a job is submitted with a model attached, the platform stages that
model's weights into the container and starts the script in prediction mode:

| The platform sets | Meaning |
|---|---|
| `TAMARIND_MODE=predict` | this run serves a model; `tm.is_predicting()` is true |
| `TAMARIND_WEIGHTS_DIR` | the directory holding the registered model: the chosen checkpoint, or the artifact directory, exactly as the run left it |
| `TAMARIND_PREDICTOR` | the `<file>.py:<Class>` of your predictor, from the tool's `finetune` block |
| `TAMARIND_INPUTS_FILE` | the job's inputs as a JSON object, each declared input by name (a file input as its path) |
| `TAMARIND_PREDICTIONS_FILE` | where the predictions CSV goes (`/app/out/predictions.csv`) |

In that mode, calling your `@tm.training_run` function does not train: the SDK imports the
predictor class, calls `load(weights_dir)`, then `predict(inputs)` once with the job's inputs, and
writes what it returns to the predictions CSV. `predict` returns a dict of column name to value
(`{"affinity": 0.42}`), or a list of such dicts for several rows. The declared `outputs` must all
be present; extra keys become extra columns. A `load` or `predict` that raises fails the job with
the exception.

Nothing in your script changes. If you would rather see the switch in `run.sh`, the explicit
entry does the same thing:

```
python -m tamarind.finetune predict
```

The same command tests a predictor on a laptop against a local artifact:

```
python -m tamarind.finetune predict --predictor model.py:BindingModel \
    --weights ./tamarind_run/model --input sequence=ACDEFGH --out preds.csv
```

`task` names what the predictions are, `"score"` for a property predictor. With `outputs` it
gives `predictions.csv` a result contract: the declared columns are ingested as molecule
properties, so pipelines and benchmarks read them. Without `task` the file is still written and
downloadable, as for any tool without a task type.

A predictor can also live in its own tool with its own image, for example a slim CPU image for
inference. Deploy that folder as a separate custom tool and say whose models it serves:

```python
@tm.predictor(inputs={"sequence": "sequence"}, outputs={"affinity": "number"},
              serves_models_from=["binder-train"])
class BindingModel: ...
```

A model trained by `binder-train` can then be attached to a job on this tool. Without
`serves_models_from`, a predictor serves the models of the tool it is deployed in.

## Deploy

A training tool is a custom tool: a folder with a `Dockerfile`, a `run.sh` that starts your
script, and a `config.json`. The image needs the SDK, so the Dockerfile installs it:

```dockerfile
RUN pip install --no-cache-dir tamarind-cli
```

(`python:*-slim` images have no `git`, so install from PyPI or a tarball URL, not `git+https://`.)
Deploy it like any other custom tool:

```
tamarind custom-tools build my-trainer ./my-trainer
```

At build, the platform reads the decorators out of your `.py` files and stores the `finetune`
block they describe on the version it builds. Your files are never rewritten: `config.json` needs
no `finetune` block, and the block lives on the version and on every run submitted against it.
An agent deploying through `deployCustomTool`, the SDK's `CustomTool.build()` and the web editor
all go through that same build, so there is one reading of the decorators and it is the
platform's. A decorator the build cannot read (a non-literal argument, say) fails the build with
the file and line.

You can also write the block by hand in `config.json`, in any language, and skip the decorators
entirely. If a folder has both, they must agree; a block that contradicts the decorators fails
the build naming both, rather than one silently winning:

```json
"finetune": {
  "entrypoint": "train.py:main",
  "trainingTimeoutHours": 12,
  "hyperparameters": {
    "lr": {"type": "float", "default": 1e-4, "min": 1e-6, "max": 1e-2},
    "epochs": {"type": "int", "default": 10},
    "rank": {"type": "int", "default": 8, "options": [4, 8, 16, 32]}
  },
  "objective": {"metric": "val/spearman", "mode": "max"},
  "plots": [{"type": "distribution", "metric": "val/spearman"}],
  "artifact": "checkpoints/best",
  "predictor": {"class": "model.py:BindingModel", "gpuType": "L4", ...},
  "evaluator": "train.py:score"
}
```

The hardware is not part of the `finetune` block: a tool written by hand sets it with
`config.json`'s own `gpuType`, `gpuCount`, `memory` and `cpu`.

The Dockerfile stays yours. Base model weights go into the image at build time; the runtime
has no network. The trained artifact goes out through `tm.artifact_dir()`, never into the image.
