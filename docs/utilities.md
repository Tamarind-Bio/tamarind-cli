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
`None`, never NaN. All take `(predictions, truths)`, in that order, as `@tm.evaluator` does.

```python
predictions = [y + random.gauss(0, 1) for y in val_y]  # stands in for a model's output
print(tm.metrics.regression(predictions, val_y, only=["spearman", "rmse"]))
print(tm.metrics.bootstrap_ci(tm.metrics.spearman, predictions, val_y, n=200))
```

`classification` and `screening` bundle the class and ranking metrics. `paired_bootstrap` says
whether two models scored on the same rows really differ, and `per_group` averages a metric over
targets so one large target does not dominate. `tm.metrics.DIRECTIONS` says whether each metric
is better high or low.

```python
other = [y + random.gauss(0, 2) for y in val_y]
print(tm.metrics.paired_bootstrap(tm.metrics.spearman, predictions, other, val_y, n=200))
```

For designed sequences: `identity`, `sequence_recovery`, `mutations`, `perplexity`, `diversity`
and `novelty`.
