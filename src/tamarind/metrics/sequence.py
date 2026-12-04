"""Sequence metrics, with no dependencies."""

from __future__ import annotations

import math
from typing import Any, Iterable, Sequence

from tamarind.metrics._core import Directions

DIRECTIONS: Directions = {"sequence_recovery": "max", "perplexity": "min"}


def identity(a: str, b: str) -> float:
    """Identical residues over aligned columns. Equal lengths are compared position by position;
    otherwise a global alignment (match 1, mismatch 0, linear gap -1) is made first."""
    if not a or not b:
        raise ValueError("identity of an empty sequence")
    if len(a) == len(b):
        return sum(x == y for x, y in zip(a, b)) / len(a)
    # (score, matches, columns) per cell, so identity comes out of one pass.
    row = [(-j, 0, j) for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        new = [(-i, 0, i)]
        for j, y in enumerate(b, 1):
            s, m, c = row[j - 1]
            up, left = row[j], new[j - 1]
            new.append(
                max(
                    (s + (x == y), m + (x == y), c + 1),
                    (up[0] - 1, up[1], up[2] + 1),
                    (left[0] - 1, left[1], left[2] + 1),
                    key=lambda cell: (cell[0], cell[1]),
                )
            )
        row = new
    _, matches, columns = row[-1]
    return matches / columns


def sequence_recovery(designed: str, native: str, mask: Sequence[Any] | None = None) -> float | None:
    """Share of positions recovered. ``mask`` limits it to the designed positions (a list of booleans,
    or of 0-based positions). Without it, every position counts, fixed ones included."""
    if len(designed) != len(native):
        raise ValueError(f"lengths differ: {len(designed)} and {len(native)}")
    if mask is None:
        index: Iterable[int] = range(len(native))
    elif len(mask) == len(native) and all(isinstance(m, bool) for m in mask):
        index = [i for i, m in enumerate(mask) if m]
    else:
        index = [int(m) for m in mask]
    picked = list(index)
    return sum(designed[i] == native[i] for i in picked) / len(picked) if picked else None


def mutations(sequence: str, parent: str) -> list[str]:
    """Substitutions as ``A23G`` (1-based). Equal lengths only."""
    if len(sequence) != len(parent):
        raise ValueError("insertions and deletions are not supported")
    return [f"{p}{i}{s}" for i, (p, s) in enumerate(zip(parent, sequence), 1) if p != s]


def perplexity(token_log_probs: Iterable[float]) -> float | None:
    """From the natural log probability of each token."""
    values = list(token_log_probs)
    return math.exp(-sum(values) / len(values)) if values else None


def diversity(sequences: Sequence[str]) -> float | None:
    """Mean (1 - identity) over all pairs of a designed set. O(n^2): sample a large set first."""
    pairs = [(a, b) for i, a in enumerate(sequences) for b in sequences[:i]]
    return sum(1 - identity(a, b) for a, b in pairs) / len(pairs) if pairs else None


def novelty(sequences: Sequence[str], reference: Sequence[str]) -> float | None:
    """Mean (1 - identity to the nearest training sequence)."""
    if not sequences or not reference:
        return None
    return sum(1 - max(identity(s, r) for r in reference) for s in sequences) / len(sequences)
