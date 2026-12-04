# Finetuning utilities

Helpers for the code around a training loop: metrics, splits and dataset checks. Call them from
your own script or notebook, or from inside your `@tm.splitter` and `@tm.evaluator`. The
decorators and the platform contract ([finetune.md](finetune.md)) do not change.

`import tamarind as tm` loads none of these until you use one, and they need nothing beyond the
standard library. Sequence-identity splits and `tm.checks.near_leakage` call MMseqs2 (`mmseqs`),
which pip cannot install: add it to your Dockerfile, or point `TAMARIND_MMSEQS` at the binary.

## In a training script

<!-- not run: part of a training script -->
```python
@tm.splitter
def split(rows):
    return tm.splits.by_identity([r["sequence"] for r in rows], threshold=0.3, seed=0)


@tm.evaluator(metrics={"spearman": "max", "rmse": "min"})
def score(predictions, truths):
    return tm.metrics.regression(predictions, truths, only=["spearman", "rmse"])
```

## Data for the examples

```python
import random

import tamarind as tm

random.seed(0)
AA = "ACDEFGHIKLMNPQRSTVWY"
parent = "".join(random.choice(AA) for _ in range(40))


def mutate(count):
    letters = list(parent)
    for at in random.sample(range(len(letters)), count):
        letters[at] = random.choice(AA)
    return "".join(letters)


sequences = [mutate(random.randint(1, 4)) for _ in range(300)]
labels = [s.count("A") + 0.5 * s.count("K") + random.gauss(0, 0.3) for s in sequences]
```

## Split without leaking

Every split returns row positions, so it can be the body of a `@tm.splitter`, and the platform
then records which rows the run was scored on. Groups are never divided, so shares are
approximate, and the same input and seed give the same split. `fractions` is the validation
share, or `(validation, test)` for a test set too.

```python
train, val = tm.splits.by_position(sequences, parent, fraction=0.2, seed=0)
train_x, train_y = [sequences[i] for i in train], [labels[i] for i in train]
val_x, val_y = [sequences[i] for i in val], [labels[i] for i in val]
findings = tm.checks.split(train_x, val_x, train_y)  # prints what it finds, never stops the run
```

| Split | Holds out |
|---|---|
| `random_split`, `stratified` | rows, or rows balanced by class |
| `group` | whole groups: a target, a parent, a clonotype |
| `by_time` | the newest rows |
| `by_mutations`, `by_position` | higher-order variants, or positions |
| `by_identity`, `cluster_by_identity` | sequence families (MMseqs2) |
| `by_interaction` | pairs where neither partner was seen |
| `fold` | one fold of a k-fold split; make `which` a hyperparameter to sweep the folds |

`tm.checks` also has `duplicates`, `leakage`, `near_leakage`, `labels`, `sequences` and
`construct_artifacts` (an affinity tag common on one side of a split only). Each returns its
findings as dicts with `check`, `severity`, `count` and `message`; a finding never raises.

## Score

The numeric metrics use the definitions Tamarind benchmarks use, so a score during training is
the score the leaderboard shows. A statistic that is undefined (one class only, too few rows) is
`None`, never NaN, and a row missing either value is left out. All take `(predictions, truths)`,
in that order, as `@tm.evaluator` does.

```python
predictions = [y + random.gauss(0, 1) for y in val_y]  # stands in for a model's output
print(tm.metrics.regression(predictions, val_y, only=["spearman", "rmse"]))
print(tm.metrics.bootstrap_ci(tm.metrics.spearman, predictions, val_y, n=200))
```

Every metric, and whether a higher or lower value is better (`tm.metrics.DIRECTIONS` has the same).
For numbers:

| Metric | Better | Measures |
|---|---|---|
| `spearman`, `pearson`, `kendall` | high | rank, linear and pairwise-order agreement |
| `r2` | high | 1 minus the squared error over the truths' variance; below 0 is worse than guessing their mean |
| `rmse`, `mae`, `median_abs_error` | low | error in the units of the truths; `rmse` weighs big misses most |
| `within_tolerance` | high | share of rows within `tolerance` of the truth |
| `ndcg` | high | how well the ranking puts the largest truths first |
| `bias` | near 0 | mean prediction minus truth; above 0 overpredicts |
| `abs_errors` | none | one absolute error per scored row, in row order; their mean is `mae` |

For labels, predicted and true classes (`positive` names the positive class, 1 by default;
`labels_at(scores, threshold)` turns scores into labels, and `confusion` returns the counts):

| Metric | Better | Measures |
|---|---|---|
| `accuracy` | high | share of rows right |
| `balanced_accuracy` | high | mean of `recall` and `specificity`, so a rare class counts |
| `f1`, `mcc` | high | precision and recall together; correlation of predicted and true labels, 0 is chance |
| `precision`, `recall` | high | how often a positive call is right; the share of true positives found |
| `specificity`, `npv` | high | the same for negatives: share of true negatives kept; how often a negative call is right |
| `fpr` | low | share of true negatives called positive |

For scores against a class (`auroc`, `auprc`, `hit_rate` and `enrichment` take
`lower_is_positive=True` when a low score marks a hit, as a docking energy does):

| Metric | Better | Measures |
|---|---|---|
| `auroc` | high | the chance a random positive outscores a random negative; 0.5 is random |
| `auprc` | high | average precision |
| `hit_rate`, `enrichment` | high | share of positives in the top `top_fraction` of scores; the same over the share in all rows, so 1 is random |
| `mean_difference`, `cohens_d` | high | mean score of positives minus negatives; the same in pooled standard deviations |

`regression`, `classification` and `screening` run a set at once and return a dict. `regression`
gives `spearman`, `pearson`, `kendall`, `rmse`, `mae`, `r2` and `bias`. `classification` takes
scores and gives `auroc`, `auprc`, `f1`, `precision`, `recall`, `mcc`, `balanced_accuracy` and
`accuracy` (labels cut at `threshold`, 0.5 by default). `screening` gives `auroc`, `auprc`,
`hit_rate` and `enrichment` over the top `top_fraction` (1% by default). `only=[...]` picks some;
any other name raises `ValueError`. A decorator argument must be a literal
([finetune.md](finetune.md)), so write `metrics={"spearman": "max"}` out instead of building it
from `DIRECTIONS`.

`bootstrap_ci` puts an interval on any metric. `paired_bootstrap` says whether two models scored
on the same rows really differ, and `per_group` averages a metric over targets so one large target
does not dominate.

```python
other = [y + random.gauss(0, 2) for y in val_y]
print(tm.metrics.paired_bootstrap(tm.metrics.spearman, predictions, other, val_y, n=200))
```

For designed sequences:

| Function | Better | Gives |
|---|---|---|
| `identity` | none | identical residues over aligned columns of two sequences |
| `sequence_recovery` | high | share of positions a design recovers; a mask limits it to the designed positions |
| `mutations` | none | the substitutions against a parent, as A23G (1-based) |
| `perplexity` | low | from the log probability of each token |
| `diversity`, `novelty` | none | mean pairwise difference within a set; mean difference from the nearest training sequence |

## All together

A whole training script with nothing but this page's helpers. Run it from an empty folder, with
no GPU and no extra package: it writes the metrics, the split and the checkpoint to
`./tamarind_run/`. The straight line fitted to one count stands in for your model. Deploying it,
and serving a model with `@tm.predictor`, are in [finetune.md](finetune.md).

```python
import json
import random

import tamarind as tm

AA = "ACDEFGHIKLMNPQRSTVWY"


def load_rows():  # stands in for reading your own table
    rng = random.Random(0)
    rows = []
    for family in range(30):
        parent = "".join(rng.choice(AA) for _ in range(40))
        for _ in range(8):
            s = "".join(c if rng.random() > 0.1 else rng.choice(AA) for c in parent)
            rows.append({"sequence": s, "family": family, "y": s.count("L") + rng.gauss(0, 0.5)})
    return rows


@tm.splitter
def split(rows):
    return tm.splits.group([r["family"] for r in rows], fractions=0.2, seed=0)


@tm.evaluator(metrics={"spearman": "max", "rmse": "min"})
def score(predictions, truths):
    return tm.metrics.regression(predictions, truths, only=["spearman", "rmse"])


@tm.training_run(timeout_hours=1, objective=("val/spearman", "max"))
def main():
    rows = load_rows()
    train, val = ([rows[i] for i in part] for part in split(rows))
    train_x, train_y = [r["sequence"] for r in train], [r["y"] for r in train]
    val_x, val_y = [r["sequence"] for r in val], [r["y"] for r in val]
    tm.checks.split(train_x, val_x, train_y)  # prints what it finds, never stops the run

    counts = [s.count("L") for s in train_x]
    mean_c, mean_y = sum(counts) / len(counts), sum(train_y) / len(train_y)
    slope = sum((c - mean_c) * (y - mean_y) for c, y in zip(counts, train_y))
    slope /= sum((c - mean_c) ** 2 for c in counts)
    predictions = [mean_y + slope * (s.count("L") - mean_c) for s in val_x]

    metrics = {f"val/{k}": v for k, v in tm.evaluate(predictions, val_y).items()}
    baseline = tm.metrics.rmse([mean_y] * len(val_y), val_y)  # always guess the training mean
    metrics["val/rmse_over_baseline"] = metrics["val/rmse"] / baseline
    tm.log(metrics, step=1)
    out = tm.checkpoint(step=1, metrics=metrics)
    (out / "model.json").write_text(json.dumps({"mean_c": mean_c, "mean_y": mean_y, "slope": slope}))
    print(metrics)


if __name__ == "__main__":
    main()
```
