"""Input coercion shared by the utilities. Accepts lists, numpy arrays, pandas Series and tensors."""

from __future__ import annotations

import math
from typing import Any, Dict

Directions = Dict[str, str]


def missing(value: Any) -> bool:
    """No value: ``None``, or NaN as pandas and numpy write a missing cell."""
    return value is None or (isinstance(value, float) and math.isnan(value))


def as_list(values: Any) -> list[Any]:
    """A flat list. A column of shape (n, 1), what most regression heads return, is flattened; any
    other 2-D input is refused."""
    if hasattr(values, "detach"):
        values = values.detach().cpu()
    out = list(values.tolist() if hasattr(values, "tolist") else values)
    if any(isinstance(v, (list, tuple)) for v in out):
        if not all(isinstance(v, (list, tuple)) and len(v) == 1 for v in out):
            raise ValueError("expected one value per row, got several")
        out = [v[0] for v in out]
    return out


def as_floats(values: Any) -> list[float]:
    return [float("nan") if v is None else float(v) for v in as_list(values)]


def paired(left: list[Any], right: list[Any]) -> tuple[list[Any], list[Any]]:
    if len(left) != len(right):
        raise ValueError(f"{len(left)} predictions for {len(right)} truths")
    return left, right
