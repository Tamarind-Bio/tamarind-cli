"""``tm.metrics``: the scores a life-science model is judged by, with no dependencies.

    @tm.evaluator(metrics={"spearman": "max", "rmse": "min"})
    def score(predictions, truths):
        return tm.metrics.regression(predictions, truths, only=["spearman", "rmse"])

``DIRECTIONS`` says whether each metric is better high (``"max"``) or low (``"min"``).
"""

from tamarind.metrics import numeric as _numeric
from tamarind.metrics import sequence as _sequence
from tamarind.metrics.numeric import (
    abs_errors,
    accuracy,
    auprc,
    auroc,
    balanced_accuracy,
    bias,
    classification,
    cohens_d,
    confusion,
    enrichment,
    f1,
    fpr,
    hit_rate,
    kendall,
    labels_at,
    mae,
    mcc,
    mean_difference,
    median_abs_error,
    ndcg,
    npv,
    pearson,
    precision,
    r2,
    recall,
    regression,
    rmse,
    screening,
    spearman,
    specificity,
    within_tolerance,
)
from tamarind.metrics.sequence import (
    diversity,
    identity,
    mutations,
    novelty,
    perplexity,
    sequence_recovery,
)
from tamarind.metrics.stats import bootstrap_ci, paired_bootstrap, per_group

DIRECTIONS = {**_numeric.DIRECTIONS, **_sequence.DIRECTIONS}

# written out so that tools reading the source see what is exported
__all__ = [
    "DIRECTIONS",
    "abs_errors",
    "accuracy",
    "auprc",
    "auroc",
    "balanced_accuracy",
    "bias",
    "bootstrap_ci",
    "classification",
    "cohens_d",
    "confusion",
    "diversity",
    "enrichment",
    "f1",
    "fpr",
    "hit_rate",
    "identity",
    "kendall",
    "labels_at",
    "mae",
    "mcc",
    "mean_difference",
    "median_abs_error",
    "mutations",
    "ndcg",
    "novelty",
    "npv",
    "paired_bootstrap",
    "pearson",
    "per_group",
    "perplexity",
    "precision",
    "r2",
    "recall",
    "regression",
    "rmse",
    "screening",
    "sequence_recovery",
    "spearman",
    "specificity",
    "within_tolerance",
]
