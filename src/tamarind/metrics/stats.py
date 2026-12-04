"""Is the difference real, and does one target dominate it? Works with any metric function."""

from __future__ import annotations

import math
import random
from typing import Any, Callable, Hashable

from tamarind.metrics._core import as_list, missing, paired

Metric = Callable[..., Any]


def _quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    at = q * (len(ordered) - 1)
    low = int(at)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (at - low)


def _take(rows: list[Any], index: list[int]) -> list[Any]:
    return [rows[i] for i in index]


def _predicted(value: Any) -> bool:
    """A value a metric scores: not missing, and not infinite (the numeric metrics drop both)."""
    return not missing(value) and not (isinstance(value, float) and math.isinf(value))


def bootstrap_ci(
    metric: Metric, predictions: Any, truths: Any, n: int = 1000, level: float = 0.95, seed: int = 0, **kwargs: Any
) -> dict[str, Any]:
    """``{"value", "low", "high", "resamples"}``: a percentile interval over the rows. Resamples where
    the metric is undefined are left out and not counted."""
    ps, ts = paired(as_list(predictions), as_list(truths))
    rng = random.Random(seed)
    values = []
    for _ in range(n):
        index = [rng.randrange(len(ps)) for _ in ps]
        value = metric(_take(ps, index), _take(ts, index), **kwargs)
        if value is not None:
            values.append(value)
    out: dict[str, Any] = {"value": metric(ps, ts, **kwargs), "low": None, "high": None, "resamples": len(values)}
    if values:
        out["low"], out["high"] = _quantile(values, (1 - level) / 2), _quantile(values, (1 + level) / 2)
    return out


def paired_bootstrap(
    metric: Metric, a: Any, b: Any, truths: Any, n: int = 1000, level: float = 0.95, seed: int = 0, **kwargs: Any
) -> dict[str, Any]:
    """Two models on the same rows: ``difference`` is metric(a) - metric(b), with an interval from
    resampling the rows both were scored on. A row either model has no prediction for is left out
    of both. ``tied`` when the interval spans 0."""
    pa, ts = paired(as_list(a), as_list(truths))
    pb, _ = paired(as_list(b), ts)
    both = [i for i, (x, y) in enumerate(zip(pa, pb)) if _predicted(x) and _predicted(y)]
    pa, pb, ts = _take(pa, both), _take(pb, both), _take(ts, both)
    rng = random.Random(seed)
    deltas = []
    for _ in range(n):
        index = [rng.randrange(len(ts)) for _ in ts]
        sample = _take(ts, index)
        va, vb = metric(_take(pa, index), sample, **kwargs), metric(_take(pb, index), sample, **kwargs)
        if va is not None and vb is not None:
            deltas.append(va - vb)
    va, vb = metric(pa, ts, **kwargs), metric(pb, ts, **kwargs)
    out: dict[str, Any] = {
        "difference": None if va is None or vb is None else va - vb,
        "low": None,
        "high": None,
        "tied": None,
        "resamples": len(deltas),
    }
    if deltas:
        out["low"], out["high"] = _quantile(deltas, (1 - level) / 2), _quantile(deltas, (1 + level) / 2)
        out["tied"] = out["low"] <= 0 <= out["high"]
    return out


def per_group(metric: Metric, predictions: Any, truths: Any, groups: Any, **kwargs: Any) -> dict[str, Any]:
    """The metric within each group (a target, a parent, a scaffold), then their mean, so a target
    with 50 rows does not outweigh one with 5. Groups where it is undefined are counted as skipped."""
    ps, ts = paired(as_list(predictions), as_list(truths))
    gs, _ = paired(as_list(groups), ts)
    rows: dict[Hashable, list[int]] = {}
    for i, g in enumerate(gs):
        rows.setdefault(g, []).append(i)
    values = {g: metric(_take(ps, ix), _take(ts, ix), **kwargs) for g, ix in rows.items()}
    defined = [v for v in values.values() if v is not None]
    return {
        "value": sum(defined) / len(defined) if defined else None,
        "groups": values,
        "skipped": len(values) - len(defined),
    }
