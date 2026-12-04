"""``tm.checks``: what is wrong with a dataset or a split, before GPU time is spent on it. Reports
and never blocks: each finding is a dict with ``check``, ``severity``, ``count`` and ``message``."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any, Iterable, Sequence

from tamarind.metrics._core import as_list, missing

Finding = dict[str, Any]
_CANONICAL = set("ACDEFGHIKLMNPQRSTVWY")
# Affinity tags and leaders seen on expressed constructs. Too short for an identity filter to notice.
TAGS = {
    "His": r"H{6,}",
    "FLAG": r"DYKDDDDK",
    "Strep-II": r"WSHPQFEK",
    "HA": r"YPYDVPDYA",
    "Myc": r"EQKLISEEDL",
    "Avi": r"GLNDIFEAQKIEWHE",
    "TEV site": r"ENLYFQ[GS]",
    "thrombin site": r"LVPRGS",
}


def _finding(check: str, severity: str, count: int, message: str) -> Finding:
    return {"check": check, "severity": severity, "count": count, "message": message}


def duplicates(inputs: Any, labels: Any = None) -> list[Finding]:
    """Repeated inputs, and the ones whose observed labels disagree."""
    rows = [str(v) for v in as_list(inputs)]
    out = []
    repeats = sum(n - 1 for n in Counter(rows).values() if n > 1)
    if repeats:
        out.append(_finding("duplicates", "warning", repeats, f"{repeats} of {len(rows)} rows repeat an earlier input"))
    if labels is not None:
        seen: dict[str, set[Any]] = {}
        for row, label in zip(rows, as_list(labels)):
            if not missing(label):
                seen.setdefault(row, set()).add(label)
        clash = sum(len(values) > 1 for values in seen.values())
        if clash:
            out.append(_finding("conflicting_labels", "warning", clash, f"{clash} inputs carry different labels"))
    return out


def leakage(train: Iterable[str], held_out: Iterable[str]) -> list[Finding]:
    """Held-out inputs that are also in training, exactly; a missing row matches nothing (``sequences``
    reports it). Near-duplicates: ``near_leakage``."""
    seen, rows = {r for r in train if not missing(r) and r}, list(held_out)
    shared = sum(r in seen for r in rows)
    if not shared:
        return []
    return [_finding("leakage", "error", shared, f"{shared} of {len(rows)} held-out rows are in the training set")]


def near_leakage(train: Sequence[str], held_out: Sequence[str], threshold: float = 0.9) -> list[Finding]:
    """Held-out sequences in a cluster with a training one, at this identity. Needs MMseqs2."""
    from tamarind.splits import cluster_by_identity

    labels = cluster_by_identity([*train, *held_out], threshold)
    seen = set(labels[: len(train)])
    close = sum(label in seen for label in labels[len(train) :])
    if not close:
        return []
    message = f"{close} of {len(held_out)} held-out sequences are within {threshold:.0%} identity of a training one"
    return [_finding("near_leakage", "error", close, message)]


def sequences(values: Iterable[str], max_length: int | None = None) -> list[Finding]:
    """Residues outside the 20, empty or missing rows, and rows longer than the model reads."""
    rows = ["" if missing(s) else s for s in values]
    odd = sum(bool(set(s.upper()) - _CANONICAL) for s in rows)
    empty = sum(not s for s in rows)
    out = []
    if odd:
        out.append(_finding("non_canonical", "warning", odd, f"{odd} sequences have a residue outside the 20"))
    if empty:
        out.append(_finding("empty", "error", empty, f"{empty} sequences are empty"))
    long = sum(len(s) > max_length for s in rows) if max_length else 0
    if long:
        message = f"{long} sequences are over {max_length} residues and would be cut"
        out.append(_finding("too_long", "warning", long, message))
    return out


def construct_artifacts(train: Sequence[str], held_out: Sequence[str], gap: float = 0.1) -> list[Finding]:
    """A tag common on one side of the split and not on the other. The model is then scored on
    construct design, not on the property."""
    out = []
    for name, pattern in TAGS.items():
        rates = [sum(bool(re.search(pattern, "" if missing(s) else s.upper())) for s in side) / max(1, len(side)) for side in (train, held_out)]
        if abs(rates[0] - rates[1]) >= gap:
            message = f"{name} tag on {rates[0]:.1%} of training and {rates[1]:.1%} of held-out sequences"
            out.append(_finding("construct_artifact", "warning", 1, message))
    return out


def labels(values: Any, rare: float = 0.05) -> list[Finding]:
    """Classes: a class below ``rare``. Numbers: no spread, or most rows at one value."""
    given = as_list(values)
    rows = [v for v in given if not missing(v)]
    out = []
    unlabelled = len(given) - len(rows)
    if unlabelled:
        out.append(_finding("missing_labels", "warning", unlabelled, f"{unlabelled} rows have no label"))
    counts = Counter(rows)
    if len(counts) == 1:
        out.append(_finding("constant_label", "error", len(rows), "every row has the same label"))
    elif len(counts) <= 20:
        for label, n in counts.items():
            if n / len(rows) < rare:
                message = f"class {label!r} is {n / len(rows):.1%} of the rows: weight the loss, watch AUPRC"
                out.append(_finding("rare_class", "warning", n, message))
    elif counts.most_common(1)[0][1] / len(rows) > 0.5:
        value, n = counts.most_common(1)[0]
        out.append(_finding("pile_up", "warning", n, f"{n / len(rows):.1%} of labels equal {value!r}: censored?"))
    return out


def split(
    train: Sequence[str], held_out: Sequence[str], train_labels: Any = None, max_length: int | None = None
) -> list[Finding]:
    """Every sequence check that needs no binary, in one call. Prints what it finds."""
    train_labels = as_list(train_labels) if train_labels is not None else None
    found = duplicates(train, train_labels) + leakage(train, held_out)
    found += sequences([*train, *held_out], max_length) + construct_artifacts(train, held_out)
    if train_labels is not None:
        found += labels(train_labels)
    for f in found:
        print(f"[tamarind] {f['severity']}: {f['message']}")
    return found
