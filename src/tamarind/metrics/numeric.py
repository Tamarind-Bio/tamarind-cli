"""Regression, classification and screening statistics, with no dependencies.

Every statistic a Tamarind benchmark computes is defined here the same way (website
``backend/app/benchmarks/domain/metrics.py``), so a model's score while training is the score its
leaderboard shows. A value that is undefined (too few rows, one class only) is ``None``, not NaN.
All take ``(predictions, truths)``, in that order, as ``@tm.evaluator`` does. A row whose
prediction or truth is missing (None, NaN, pandas NA) is left out; the numeric metrics also leave
out infinite values.
"""

from __future__ import annotations

import math
import statistics
from typing import Any, Sequence

from tamarind.metrics._core import Directions, as_floats, as_list, missing, paired

DIRECTIONS: Directions = {
    "spearman": "max",
    "pearson": "max",
    "kendall": "max",
    "r2": "max",
    "within_tolerance": "max",
    "rmse": "min",
    "mae": "min",
    "median_abs_error": "min",
    "auroc": "max",
    "auprc": "max",
    "hit_rate": "max",
    "enrichment": "max",
    "ndcg": "max",
    "mean_difference": "max",
    "cohens_d": "max",
    "accuracy": "max",
    "balanced_accuracy": "max",
    "f1": "max",
    "precision": "max",
    "recall": "max",
    "mcc": "max",
    "specificity": "max",
    "npv": "max",
    "fpr": "min",
}


def _finite(predictions: Any, truths: Any) -> list[tuple[float, float]]:
    pairs = zip(*paired(as_floats(predictions), as_floats(truths)))
    return [(p, t) for p, t in pairs if math.isfinite(p) and math.isfinite(t)]


def _ranks(values: Sequence[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for index in order[i : j + 1]:
            ranks[index] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def _correlation(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    if len(xs) < 3:
        return None
    try:
        return statistics.correlation(xs, ys)
    except statistics.StatisticsError:
        return None


# ---- numbers --------------------------------------------------------------------------------------


def pearson(predictions: Any, truths: Any) -> float | None:
    """Pearson's r. None below 3 rows, or when either side is constant."""
    clean = _finite(predictions, truths)
    return _correlation([p for p, _ in clean], [t for _, t in clean])


def spearman(predictions: Any, truths: Any) -> float | None:
    """Spearman's rho: Pearson's r on the ranks, tied values sharing their mean rank."""
    clean = _finite(predictions, truths)
    return _correlation(_ranks([p for p, _ in clean]), _ranks([t for _, t in clean]))


def _ties(ordered: Sequence[Any]) -> int:
    """Pairs of equal values in a sorted sequence."""
    count = run = 0
    for i in range(1, len(ordered) + 1):
        if i < len(ordered) and ordered[i] == ordered[i - 1]:
            run += 1
        else:
            count += run * (run + 1) // 2
            run = 0
    return count


def _sort_swaps(values: list[float]) -> tuple[list[float], int]:
    """Sorted, and how many inversions sorting removed."""
    if len(values) < 2:
        return values, 0
    middle = len(values) // 2
    left, a = _sort_swaps(values[:middle])
    right, b = _sort_swaps(values[middle:])
    out: list[float] = []
    swaps, i, j = a + b, 0, 0
    while i < len(left) and j < len(right):
        if right[j] < left[i]:
            out.append(right[j])
            swaps += len(left) - i
            j += 1
        else:
            out.append(left[i])
            i += 1
    return out + left[i:] + right[j:], swaps


def kendall(predictions: Any, truths: Any) -> float | None:
    """Kendall's tau-b, by Knight's O(n log n) algorithm."""
    clean = sorted(_finite(predictions, truths))
    n = len(clean)
    if n < 3:
        return None
    total = n * (n - 1) // 2
    tied_x, tied_both = _ties([x for x, _ in clean]), _ties(clean)
    ys, swaps = _sort_swaps([y for _, y in clean])
    tied_y = _ties(ys)
    denominator = math.sqrt((total - tied_x) * (total - tied_y))
    if denominator == 0:
        return None
    return (total - tied_x - tied_y + tied_both - 2 * swaps) / denominator


def abs_errors(predictions: Any, truths: Any) -> list[float]:
    """One absolute error per scored row, in row order. A row missing either value, or infinite,
    is left out, so the mean of this list is ``mae``."""
    return [abs(p - t) for p, t in _finite(predictions, truths)]


def mae(predictions: Any, truths: Any) -> float | None:
    """Mean absolute error, in the units of the truths."""
    clean = _finite(predictions, truths)
    return statistics.fmean(abs(p - t) for p, t in clean) if clean else None


def median_abs_error(predictions: Any, truths: Any) -> float | None:
    """Median absolute error: a few large misses move it less than they move ``mae``."""
    clean = _finite(predictions, truths)
    return statistics.median(abs(p - t) for p, t in clean) if clean else None


def rmse(predictions: Any, truths: Any) -> float | None:
    """Root mean squared error, in the truths' units; big misses count more than in ``mae``."""
    clean = _finite(predictions, truths)
    return math.sqrt(statistics.fmean((p - t) ** 2 for p, t in clean)) if clean else None


def bias(predictions: Any, truths: Any) -> float | None:
    """Mean predicted - measured; positive overpredicts. Best closest to 0, so it has no direction."""
    clean = _finite(predictions, truths)
    return statistics.fmean(p - t for p, t in clean) if clean else None


def r2(predictions: Any, truths: Any) -> float | None:
    """1 - SS_res / SS_tot of the predictions as they are, so it can be negative."""
    clean = _finite(predictions, truths)
    if len(clean) < 3:
        return None
    mean = statistics.fmean(t for _, t in clean)
    total = sum((t - mean) ** 2 for _, t in clean)
    return 1 - sum((p - t) ** 2 for p, t in clean) / total if total else None


def within_tolerance(predictions: Any, truths: Any, tolerance: float) -> float | None:
    """Share of rows where ``|prediction - truth| <= tolerance``. It needs ``tolerance``, so no
    bundle has it."""
    clean = _finite(predictions, truths)
    return sum(abs(p - t) <= tolerance for p, t in clean) / len(clean) if clean else None


# ---- labels ---------------------------------------------------------------------------------------


def confusion(predictions: Any, truths: Any, positive: Any = 1) -> dict[str, int]:
    """Counts over predicted labels. Use ``labels_at`` first to cut a score. A row missing either
    label is left out, as the benchmarks leave it out."""
    out = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for p, t in _labelled(predictions, truths):
        out[("t" if (p == positive) == (t == positive) else "f") + ("p" if p == positive else "n")] += 1
    return out


def _labelled(predictions: Any, truths: Any) -> list[tuple[Any, Any]]:
    pairs = zip(*paired(as_list(predictions), as_list(truths)))
    return [(p, t) for p, t in pairs if not missing(p) and not missing(t)]


def labels_at(
    scores: Any, threshold: float, positive: Any = 1, negative: Any = 0, lower_is_positive: bool = False
) -> list[Any]:
    """Cut scores into labels: positive at or above the threshold (at or below it when reversed).
    A non-finite score is neither label (``None``)."""
    out = []
    for s in as_floats(scores):
        hit = s <= threshold if lower_is_positive else s >= threshold
        out.append(None if not math.isfinite(s) else positive if hit else negative)
    return out


def accuracy(predictions: Any, truths: Any) -> float | None:
    """Share of rows whose predicted label equals the true one. Cut a score with ``labels_at``."""
    rows = _labelled(predictions, truths)
    return sum(p == t for p, t in rows) / len(rows) if rows else None


def f1(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """F1 of the ``positive`` class: 2 tp / (2 tp + fp + fn). None when no row is or is called
    positive."""
    c = confusion(predictions, truths, positive)
    bottom = 2 * c["tp"] + c["fp"] + c["fn"]
    return 2 * c["tp"] / bottom if bottom else None


def precision(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """tp / (tp + fp): how often a positive call is right. None when nothing is called positive."""
    c = confusion(predictions, truths, positive)
    return c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else None


def recall(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """tp / (tp + fn): the share of true positives found (sensitivity). None if none is positive."""
    c = confusion(predictions, truths, positive)
    return c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else None


def specificity(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """tn / (tn + fp): the share of true negatives kept. None when no row is negative."""
    c = confusion(predictions, truths, positive)
    return c["tn"] / (c["tn"] + c["fp"]) if c["tn"] + c["fp"] else None


def fpr(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """fp / (fp + tn), the false positive rate: 1 - specificity. None when no row is negative."""
    c = confusion(predictions, truths, positive)
    return c["fp"] / (c["fp"] + c["tn"]) if c["fp"] + c["tn"] else None


def npv(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """tn / (tn + fn): how often a negative call is right. None when nothing is called negative."""
    c = confusion(predictions, truths, positive)
    return c["tn"] / (c["tn"] + c["fn"]) if c["tn"] + c["fn"] else None


def balanced_accuracy(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """Mean of ``recall`` and ``specificity``, so a rare class cannot hide behind the common one."""
    sensitivity = recall(predictions, truths, positive)
    spec = specificity(predictions, truths, positive)
    return None if sensitivity is None or spec is None else (sensitivity + spec) / 2


def mcc(predictions: Any, truths: Any, positive: Any = 1) -> float | None:
    """Matthews correlation of predicted and true labels: 1 perfect, 0 chance, -1 inverted. None
    when the predictions or the truths are all one class."""
    c = confusion(predictions, truths, positive)
    tp, fp, fn, tn = c["tp"], c["fp"], c["fn"], c["tn"]
    bottom = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return (tp * tn - fp * fn) / bottom if bottom else None


# ---- scores against a class -----------------------------------------------------------------------


def _scored(scores: Any, truths: Any, positive: Any, lower: bool) -> list[tuple[float, bool]]:
    sign = -1.0 if lower else 1.0
    pairs = zip(*paired(as_floats(scores), as_list(truths)))
    return [(sign * s, t == positive) for s, t in pairs if math.isfinite(s) and not missing(t)]


def auroc(scores: Any, truths: Any, positive: Any = 1, lower_is_positive: bool = False) -> float | None:
    """Chance that a random positive scores above a random negative, ties counting half; 0.5 is
    random. None unless both classes are present. ``lower_is_positive``: a low score is a hit."""
    clean = _scored(scores, truths, positive, lower_is_positive)
    n_pos = sum(hit for _, hit in clean)
    n_neg = len(clean) - n_pos
    if not n_pos or not n_neg:
        return None
    ranked = _ranks([s for s, _ in clean])
    rank_sum = sum(r for r, (_, hit) in zip(ranked, clean) if hit)
    return (rank_sum - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def auprc(scores: Any, truths: Any, positive: Any = 1, lower_is_positive: bool = False) -> float | None:
    """Average precision; tied scores enter together."""
    clean = sorted(_scored(scores, truths, positive, lower_is_positive), key=lambda st: -st[0])
    total = sum(hit for _, hit in clean)
    if total == 0 or total == len(clean):
        return None
    area, tp, i = 0.0, 0, 0
    while i < len(clean):
        j = i
        while j < len(clean) and clean[j][0] == clean[i][0]:
            j += 1
        group = sum(hit for _, hit in clean[i:j])
        tp += group
        area += group / total * (tp / j)
        i = j
    return area


def _top(clean: list[tuple[float, bool]], fraction: float) -> tuple[float, int]:
    ordered = sorted(clean, key=lambda st: -st[0])
    size = max(1, math.ceil(fraction * len(ordered) - 1e-9))
    cutoff = ordered[size - 1][0]
    above = [hit for s, hit in ordered if s > cutoff]
    tied = [hit for s, hit in ordered if s == cutoff]
    return sum(above) + (size - len(above)) * sum(tied) / len(tied), size


def hit_rate(
    scores: Any, truths: Any, positive: Any = 1, top_fraction: float = 0.1, lower_is_positive: bool = False
) -> float | None:
    """Share of positives in the top fraction by score; rows tied at the cutoff share its places."""
    clean = _scored(scores, truths, positive, lower_is_positive)
    if not clean:
        return None
    hits, size = _top(clean, top_fraction)
    return hits / size


def enrichment(
    scores: Any, truths: Any, positive: Any = 1, top_fraction: float = 0.01, lower_is_positive: bool = False
) -> float | None:
    """Hit rate in the top fraction over the share of positives overall; 1 is random."""
    clean = _scored(scores, truths, positive, lower_is_positive)
    total = sum(hit for _, hit in clean)
    if not total:
        return None
    hits, size = _top(clean, top_fraction)
    return (hits / size) / (total / len(clean))


def _by_class(scores: Any, truths: Any, positive: Any) -> tuple[list[float], list[float]]:
    clean = _scored(scores, truths, positive, False)
    return [s for s, hit in clean if hit], [s for s, hit in clean if not hit]


def mean_difference(scores: Any, truths: Any, positive: Any = 1) -> float | None:
    """Mean score of the ``positive`` class minus the mean score of the rest. None unless both
    classes are present."""
    pos, neg = _by_class(scores, truths, positive)
    return sum(pos) / len(pos) - sum(neg) / len(neg) if pos and neg else None


def cohens_d(scores: Any, truths: Any, positive: Any = 1) -> float | None:
    """``mean_difference`` over the pooled standard deviation. None with under 2 rows in a class,
    or when there is no spread."""
    pos, neg = _by_class(scores, truths, positive)
    if len(pos) < 2 or len(neg) < 2:
        return None
    spread = statistics.variance(pos) * (len(pos) - 1) + statistics.variance(neg) * (len(neg) - 1)
    pooled = math.sqrt(spread / (len(pos) + len(neg) - 2))
    return (sum(pos) / len(pos) - sum(neg) / len(neg)) / pooled if pooled else None


def ndcg(predictions: Any, truths: Any, k: int | None = None) -> float | None:
    """How well the ranking puts the largest measured values first. New: benchmarks have no NDCG.
    Gains are the truths shifted to start at 0. Rows with tied predictions share their places, so
    the score does not depend on row order (scikit-learn's ``ndcg_score`` does the same)."""
    clean = _finite(predictions, truths)
    if not clean:
        return None
    floor = min(t for _, t in clean)
    last = len(clean) if k is None else k

    def dcg(side: int) -> float:
        ordered = sorted(clean, key=lambda pt: -pt[side])
        total, start = 0.0, 0
        while start < len(ordered):
            end = start
            while end < len(ordered) and ordered[end][side] == ordered[start][side]:
                end += 1
            places = sum(1 / math.log2(i + 2) for i in range(start, min(end, last)))
            total += places * sum(t - floor for _, t in ordered[start:end]) / (end - start)
            start = end
        return total

    ideal = dcg(1)
    return dcg(0) / ideal if ideal else None


# ---- bundles: the body of an @tm.evaluator --------------------------------------------------------


def _pick(values: dict[str, Any], only: Sequence[str] | None) -> dict[str, Any]:
    if only is None:
        return values
    unknown = sorted(set(only) - set(values))
    if unknown:
        raise ValueError(f"unknown metrics {unknown}; choose from {sorted(values)}")
    return {name: values[name] for name in only}


def regression(predictions: Any, truths: Any, only: Sequence[str] | None = None) -> dict[str, Any]:
    """``spearman``, ``pearson``, ``kendall``, ``rmse``, ``mae``, ``r2`` and ``bias`` in one dict.
    ``only`` picks some of them; any other name raises ValueError."""
    predictions, truths = as_list(predictions), as_list(truths)
    fns = (spearman, pearson, kendall, rmse, mae, r2, bias)
    return _pick({fn.__name__: fn(predictions, truths) for fn in fns}, only)


def classification(
    scores: Any, truths: Any, positive: Any = 1, threshold: float = 0.5, only: Sequence[str] | None = None
) -> dict[str, Any]:
    """From scores: ``auroc`` and ``auprc`` on the score; ``f1``, ``precision``, ``recall``,
    ``mcc``, ``balanced_accuracy`` and ``accuracy`` on the score cut at ``threshold``. ``only``
    picks some."""
    scores = as_list(scores)
    actual = as_list(truths)
    labels = labels_at(scores, threshold, positive=True, negative=False)
    kept = [(p, t == positive) for p, t in zip(*paired(labels, actual)) if p is not None and not missing(t)]
    ps, ts = [p for p, _ in kept], [t for _, t in kept]
    values: dict[str, Any] = {"auroc": auroc(scores, actual, positive), "auprc": auprc(scores, actual, positive)}
    for fn in (f1, precision, recall, mcc, balanced_accuracy):
        values[fn.__name__] = fn(ps, ts, True)
    values["accuracy"] = accuracy(ps, ts)
    return _pick(values, only)


def screening(
    scores: Any,
    truths: Any,
    positive: Any = 1,
    top_fraction: float = 0.01,
    lower_is_positive: bool = False,
    only: Sequence[str] | None = None,
) -> dict[str, Any]:
    """For a screen: ``auroc``, ``auprc``, and ``hit_rate`` and ``enrichment`` over the top
    ``top_fraction`` of scores (1% by default). ``lower_is_positive`` if a low score marks a hit."""
    args = (as_list(scores), as_list(truths), positive)
    return _pick(
        {
            "auroc": auroc(*args, lower_is_positive),
            "auprc": auprc(*args, lower_is_positive),
            "hit_rate": hit_rate(*args, top_fraction, lower_is_positive),
            "enrichment": enrichment(*args, top_fraction, lower_is_positive),
        },
        only,
    )
