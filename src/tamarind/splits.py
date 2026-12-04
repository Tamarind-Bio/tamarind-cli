"""``tm.splits``: train/validation splits that do not leak. Each returns row positions, so it is the
body of a ``@tm.splitter`` and the platform records which rows were scored.

    @tm.splitter
    def split(rows):
        return tm.splits.by_identity([r["sequence"] for r in rows], threshold=0.3, seed=0)

``fractions`` is the validation share, or ``(validation, test)``. Groups are never divided, so the
shares are approximate. The same input and seed give the same split.
"""

from __future__ import annotations

import os
import random
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Hashable, Sequence

from tamarind.metrics._core import as_list
from tamarind.metrics.sequence import mutations

Fractions = float | tuple[float, float]
Parts = tuple[list[int], ...]


def _held_out(fractions: Fractions) -> tuple[float, ...]:
    shares = fractions if isinstance(fractions, tuple) else (fractions,)
    if not all(0 < s < 1 for s in shares) or sum(shares) >= 1:
        raise ValueError(f"held-out fractions must be above 0 and leave rows to train on: {fractions}")
    return shares


def group(labels: Any, fractions: Fractions = 0.2, seed: int = 0) -> Parts:
    """Rows sharing a label (a clonotype, a target, a parent) stay together. Groups are shuffled and
    each goes to the held-out part with the most room left that it fits; the rest, and any group too
    big for one, train."""
    values = as_list(labels)
    shares = _held_out(fractions)
    rows: dict[Hashable, list[int]] = {}
    for i, label in enumerate(values):
        rows.setdefault(label, []).append(i)
    if len(rows) <= len(shares):
        raise ValueError(f"{len(rows)} group(s) cannot fill {len(shares) + 1} parts")
    order = list(rows)
    random.Random(seed).shuffle(order)
    held: list[list[int]] = [[] for _ in shares]
    train: list[int] = []
    caps = [share * len(values) + 0.5 for share in shares]
    for n, label in enumerate(order, 1):
        members = rows[label]
        fits = [k for k, part in enumerate(held) if len(part) + len(members) <= caps[k]]
        if fits and (train or n < len(order)):  # the last group trains if nothing else does
            held[max(fits, key=lambda k: (caps[k] - len(held[k]), -k))].extend(members)
        else:
            train.extend(members)
    for part in held:
        if not part:
            # Every group was too big: the smallest training group is the least bad choice.
            label = min((g for g in rows if rows[g][0] in set(train)), key=lambda g: len(rows[g]))
            part.extend(rows[label])
            train = [i for i in train if i not in set(rows[label])]
    if not train:
        raise ValueError("nothing left to train on")
    return tuple(sorted(part) for part in (train, *held))


def random_split(n: int, fractions: Fractions = 0.2, seed: int = 0) -> Parts:
    """Use only when rows are unrelated. Near-duplicates across it make a score look better than it is."""
    return group(range(n), fractions, seed)


def stratified(labels: Any, fractions: Fractions = 0.2, seed: int = 0) -> Parts:
    """Each class keeps its share in every part. For classes, not numbers."""
    values = as_list(labels)
    rows: dict[Hashable, list[int]] = {}
    for i, label in enumerate(values):
        rows.setdefault(label, []).append(i)
    parts: list[list[int]] = [[] for _ in range(len(_held_out(fractions)) + 1)]
    for k, label in enumerate(sorted(rows, key=str)):
        members = rows[label]
        if len(members) < len(parts):
            raise ValueError(f"class {label!r} has {len(members)} row(s) for {len(parts)} parts")
        for part, index in zip(parts, random_split(len(members), fractions, seed + k)):
            part.extend(members[i] for i in index)
    return tuple(sorted(part) for part in parts)


def by_time(times: Any, fractions: Fractions = 0.2) -> Parts:
    """Train on the earliest rows, hold out the latest: how the model will be used. Rows sharing a
    time are never divided: each cut moves to the nearest change of time. With two fractions the
    test set is the newest."""
    values = as_list(times)
    shares = _held_out(fractions)
    order = sorted(range(len(values)), key=lambda i: values[i])
    cuts = [round(len(values) * (1 - sum(shares[k:]))) for k in range(len(shares))]
    bounds = [b for b in range(1, len(order)) if values[order[b]] != values[order[b - 1]]]
    edges = [0]
    for k, cut in enumerate(cuts):
        room = [b for b in bounds if b > edges[-1]]
        usable = room[: len(room) - (len(cuts) - k - 1)]  # leave a boundary for each later part
        if not usable:
            raise ValueError("a part is empty: too many rows share a time")
        edges.append(min(usable, key=lambda b: (abs(b - cut), -b)))  # equally near: the later one
    edges.append(len(order))
    return tuple(sorted(order[a:b]) for a, b in zip(edges, edges[1:]))


def by_mutations(sequences: Sequence[str], parent: str, train_max: int = 1) -> Parts:
    """Variant data: train on variants with up to ``train_max`` substitutions, hold out the rest."""
    counts = [len(mutations(s, parent)) for s in sequences]
    train = [i for i, c in enumerate(counts) if c <= train_max]
    held = [i for i, c in enumerate(counts) if c > train_max]
    if not train or not held:
        raise ValueError(f"no variants on one side of {train_max} substitutions")
    return train, held


def by_position(sequences: Sequence[str], parent: str, fraction: float = 0.2, seed: int = 0) -> Parts:
    """Variant data: hold out positions. A variant touching any held-out position is validation."""
    sites = [{int(m[1:-1]) for m in mutations(s, parent)} for s in sequences]
    every = sorted(set().union(*sites))
    random.Random(seed).shuffle(every)
    out = set(every[: max(1, round(fraction * len(every)))])
    held = [i for i, s in enumerate(sites) if s & out]
    train = [i for i, s in enumerate(sites) if not s & out]
    if not train or not held:
        raise ValueError("no variants on one side of the split")
    return train, held


def cluster_by_identity(sequences: Sequence[str], threshold: float = 0.3, coverage: float = 0.8) -> list[int]:
    """A cluster number per sequence, by MMseqs2. The binary must be in the image (training has no
    network); there is no approximate fallback, so a split never means something else silently."""
    binary = os.environ.get("TAMARIND_MMSEQS") or shutil.which("mmseqs")
    if not binary:
        raise RuntimeError("by_identity needs MMseqs2 in the image: `RUN apt-get install -y mmseqs2`")
    with tempfile.TemporaryDirectory() as tmp:
        fasta = Path(tmp) / "in.fasta"
        fasta.write_text("".join(f">{i}\n{s}\n" for i, s in enumerate(sequences)))
        command = [binary, "easy-cluster", str(fasta), f"{tmp}/out", f"{tmp}/work"]
        command += ["--min-seq-id", str(threshold), "-c", str(coverage), "--cov-mode", "0"]
        done = subprocess.run(command, capture_output=True, text=True)
        if done.returncode:
            raise RuntimeError(f"mmseqs failed: {(done.stderr or done.stdout).strip()[-500:]}")
        heads = {}
        for line in (Path(tmp) / "out_cluster.tsv").read_text().splitlines():
            head, member = line.split("\t")
            heads[int(member)] = int(head)
    if len(heads) != len(sequences):
        raise RuntimeError(f"mmseqs placed {len(heads)} of {len(sequences)} sequences")
    return [heads[i] for i in range(len(sequences))]


def by_identity(
    sequences: Sequence[str],
    threshold: float = 0.3,
    fractions: Fractions = 0.2,
    coverage: float = 0.8,
    seed: int = 0,
) -> Parts:
    """Cluster by sequence identity, then split by cluster."""
    return group(cluster_by_identity(sequences, threshold, coverage), fractions, seed)


def fold(n_or_groups: Any, k: int = 5, which: int = 0, seed: int = 0) -> Parts:
    """One fold of a k-fold split: ``(train, validation)``. Pass a row count, or a group per row to
    keep groups whole (clusters from ``cluster_by_identity``, say). Make ``which`` a hyperparameter:
    a sweep over it runs one fold per run, which is how experiments average them."""
    if k < 2:
        raise ValueError(f"a k-fold split needs k of at least 2, not {k}")
    groups = list(range(n_or_groups)) if isinstance(n_or_groups, int) else as_list(n_or_groups)
    if not 0 <= which < k:
        raise ValueError(f"which must be from 0 to {k - 1}")
    sizes: dict[Hashable, int] = {}
    for g in groups:
        sizes[g] = sizes.get(g, 0) + 1
    if len(sizes) < k:
        raise ValueError(f"{len(sizes)} group(s) cannot make {k} folds")
    order = list(sizes)
    random.Random(seed).shuffle(order)
    load = [0] * k
    home: dict[Hashable, int] = {}
    for g in sorted(order, key=lambda label: -sizes[label]):  # stable: equal sizes stay shuffled
        home[g] = load.index(min(load))
        load[home[g]] += sizes[g]
    held = [i for i, g in enumerate(groups) if home[g] == which]
    return [i for i, g in enumerate(groups) if home[g] != which], held


def _components(left: list[Any], right: list[Any]) -> list[int]:
    """A number per pair: pairs joined by a shared left or right group, through any chain, share one."""
    parent = list(range(len(left)))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for side in (left, right):
        first: dict[Hashable, int] = {}
        for i, g in enumerate(side):
            parent[root(i)] = root(first.setdefault(g, i))
    return [root(i) for i in range(len(left))]


def by_interaction(left_groups: Any, right_groups: Any, fraction: float = 0.2, seed: int = 0) -> Parts:
    """Paired inputs (antibody and antigen, protein and ligand): a validation pair shares neither side's
    group with training. Pass a group per row for each side (``cluster_by_identity``, a scaffold, an
    id). When the pairs fall into separate sets (each antibody with its own antigen) whole sets are
    held out and no pair is lost. When one set links most of them (a full cross) the pairs with one
    side in each are in neither part, and how many is printed."""
    left, right = as_list(left_groups), as_list(right_groups)
    if len(left) != len(right):
        raise ValueError(f"{len(left)} left groups for {len(right)} right groups")
    _held_out(fraction)
    linked = _components(left, right)
    sizes = Counter(linked)
    if len(sizes) > 1 and max(sizes.values()) <= (1 - fraction) * len(linked):
        return group(linked, fraction, seed)
    rng = random.Random(seed)

    def hold(groups: list[Any]) -> set[Hashable]:
        counts = Counter(groups)
        order = list(counts)
        rng.shuffle(order)
        held: set[Hashable] = set()
        rows = 0
        for g in order:
            if rows >= len(groups) * fraction**0.5:
                break
            held.add(g)
            rows += counts[g]
        return held

    for _ in range(20):  # another order when one leaves a part empty
        held_left, held_right = hold(left), hold(right)
        sides = [(a in held_left, b in held_right) for a, b in zip(left, right)]
        train = [i for i, side in enumerate(sides) if side == (False, False)]
        held = [i for i, side in enumerate(sides) if side == (True, True)]
        if train and held:
            break
    else:
        raise ValueError("no pairs on one side of the split: too few groups, or the two sides go together")
    print(f"[tamarind] by_interaction: {len(sides) - len(train) - len(held)} of {len(sides)} pairs are in neither part")
    return train, held
