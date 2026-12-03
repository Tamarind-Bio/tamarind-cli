"""Reporting the data a run used: ``tm.log_dataset`` and the ``@tm.splitter`` hook.

A run reports, per role (``train``, ``validation``, ``test``), how many rows it used and a
fingerprint of them. The platform compares runs of an experiment only when their validation
fingerprints match, so "these two runs were scored on the same rows" is something the script
says and not something the platform guesses from input files.

Only the fingerprint, the row count and a name leave the process: one JSON line in
``datasets.jsonl`` beside the metrics file. The rows themselves are never written.

The fingerprint does not depend on row order (shuffling the validation set does not change
it) and does depend on how often a row occurs. Each row is reduced to a canonical form and
hashed; the row hashes are added, and the sum is hashed with the row count.

Canonical form of a row: a mapping is its items in the order of its keys' own canonical forms
(so the order it was built in does not matter, and the keys ``1`` and ``"1"`` differ); a sequence
is its items in order; a number, string, bool or None is itself (a NaN is None, and an integral float such as
``3.0`` is still a float, so it differs from the integer ``3``); bytes are bytes; a set is its
members in no order; an array or tensor is its dtype, shape and bytes, and a numpy or torch
scalar is the number it holds. A pandas DataFrame is a sequence of mappings from column name to
value, the index left out, and so is a dict of equal-length columns. A file's path stands for
the file's lines. A date or timestamp is its ISO form under a tag of its own, so it is not the
string that spells it. Any other ``Sequence`` is its items, as a list's. Anything else is its
type's qualified name and its ``repr``, when its type defines one. None of this is decided by
the methods a value happens to have: only Python's own types, numpy, torch and pandas values
are read as numbers, dates or arrays, and a container of an unknown kind is refused. A value with
no form of its own (an object whose repr is its address), a row nested too deep to walk, and
an iterator, which can be read only once, are refused: the set is then not recorded, rather
than recorded under a fingerprint that would not mean what it says.

Nothing here raises into the training script, and nothing makes a network call.
"""

from __future__ import annotations

from collections import abc as _abc
import datetime as _dt
import hashlib
import itertools
import json
import math
import os
import sys
import time
from typing import Any, Iterable, Iterator, Mapping, Sequence

ROLES = ("train", "validation", "test")
DATASETS_FILENAME = "datasets.jsonl"
#: The fingerprint's scheme. A change to the canonical form or the combination is a new prefix,
#: so a fingerprint from one scheme is never compared equal to one from another.
SCHEME = "tm1"
#: How deep a row's values may nest. Past it the row is refused, not approximated.
MAX_DEPTH = 32
MAX_NAME_LENGTH = 200

_MODULUS = 1 << 256
_ALIASES = {"val": "validation", "valid": "validation", "eval": "validation", "training": "train"}


def _note(message: str) -> None:
    print(f"[tamarind] {message}", file=sys.stderr)


def _array_parts(value: Any) -> tuple[str, tuple[int, ...], bytes, str] | None:
    """``(dtype, shape, bytes, kind)`` of a numpy array or a tensor that converts to one, else
    None. ``kind`` is numpy's one-letter dtype kind (``i`` integer, ``f`` float, ``M`` datetime),
    or ``x`` for extended precision (longdouble, clongdouble), which has no Python number to
    unwrap to and whose bytes include padding that is not part of the value."""
    if _root(value) == "torch":
        try:
            value = value.detach().cpu().numpy()
        except Exception:  # noqa: BLE001 - the caller refuses what it cannot read
            return None
    if _root(value) != "numpy":
        return None
    shape = getattr(value, "shape", None)
    dtype = getattr(value, "dtype", None)
    if shape is None or dtype is None:
        return None
    try:
        if getattr(dtype, "hasobject", False):  # an object array's bytes are pointers
            return None
        if getattr(dtype, "names", None):
            # A structured record's bytes include the padding between its fields, which is not
            # part of any field and need not be the same twice. Read field by field instead.
            return None
        if getattr(dtype, "kind", "") in ("f", "c"):
            # Equal numbers, one encoding, as for a scalar: -0.0 is 0.0, and every NaN (whatever
            # bits it carries) is the one NaN. Adding 0.0 clears the sign of a zero.
            numpy = sys.modules.get("numpy")
            if numpy is not None:

                def clean(part: Any) -> Any:
                    return numpy.where(numpy.isnan(part), numpy.nan, part) + 0.0

                if getattr(dtype, "kind", "") == "c":
                    # Each component on its own: (nan, 1) and (nan, 2) are different numbers.
                    cleaned = numpy.empty(shape, dtype=dtype)
                    cleaned.real = clean(value.real)
                    cleaned.imag = clean(value.imag)
                    value = cleaned
                else:
                    value = clean(value).astype(dtype)
        tobytes = getattr(value, "tobytes", None)
        if not callable(tobytes):
            return None
        kind = "x" if getattr(dtype, "char", "") in ("g", "G") else str(getattr(dtype, "kind", ""))
        return str(dtype), tuple(int(n) for n in shape), tobytes(), kind
    except Exception:  # noqa: BLE001
        return None


def _update(digest: Any, value: Any, depth: int = 0) -> None:
    """Feed ``value``'s canonical form into ``digest``.

    Every form starts with its own one-byte tag and carries its own length, and a value is never
    turned into a value of another form before it is tagged (a date is not hashed as the string
    that spells it, a mapping's key not as its ``str``), so no two different values share an
    encoding. The one deliberate exception: a numpy or torch scalar is the Python number it
    holds, so a row read through numpy and the same row read as plain Python agree.
    """
    if depth > MAX_DEPTH:
        # Too deep to walk, or a cycle. Not hashed some other way: any stand-in (its repr, its
        # type) would make equal rows differ or different rows match.
        raise ValueError(f"a row nests more than {MAX_DEPTH} levels deep (or contains itself)")
    if value is None:
        digest.update(b"n")
    elif isinstance(value, bool):
        digest.update(b"b1" if value else b"b0")
    elif isinstance(value, int):
        # int.__repr__ and float.__repr__, not repr(): a subclass (numpy.float64, an IntEnum)
        # prints as itself, and the number it holds is what the row contains.
        text = int.__repr__(value).encode()
        digest.update(b"i%d:" % len(text) + text)
    elif isinstance(value, float):
        if math.isnan(value):
            digest.update(b"n")
        else:
            # -0.0 == 0.0: equal numbers, one encoding.
            text = float.__repr__(0.0 if value == 0 else value).encode()
            digest.update(b"f%d:" % len(text) + text)
    elif isinstance(value, complex):
        # Its two components, each as a float is (so -0.0 is 0.0 and a NaN is the one NaN).
        digest.update(b"c")
        _update(digest, float(value.real), depth + 1)
        _update(digest, float(value.imag), depth + 1)
    elif isinstance(value, str):
        text = str.encode(value, "utf-8", "surrogatepass")
        digest.update(b"s%d:" % len(text) + text)
    elif isinstance(value, (bytes, bytearray, memoryview)):
        raw = bytes(value)
        digest.update(b"y%d:" % len(raw) + raw)
    elif isinstance(value, (Mapping, _Labelled)):
        # Each key in its own canonical form (so 1 and "1" are different keys), and the items
        # in the order of (key form, value form), so neither the order a mapping was built in
        # nor the order of two keys that share a form is part of it. Keys can share a form: a
        # row built from columns (_Labelled) may repeat a label, and a dict may hold None beside
        # a NaN, which are both "missing" here as keys as they are as values.
        pairs = value.items() if isinstance(value, Mapping) else value
        items = sorted(
            _canonical_hash(key, depth + 1) + _canonical_hash(item, depth + 1)
            for key, item in pairs
        )
        digest.update(b"m%d:" % len(items))
        for pair in items:
            digest.update(pair)
    elif isinstance(value, (list, tuple)):
        digest.update(b"l%d:" % len(value))
        for item in value:
            _update(digest, item, depth + 1)
    elif isinstance(value, (set, frozenset)):
        # A set has no order of its own: its members' hashes, sorted.
        members = sorted(_canonical_hash(item, depth + 1) for item in value)
        digest.update(b"e%d:" % len(members))
        for member in members:
            digest.update(member)
    elif isinstance(value, (_dt.date, _dt.time)):
        # A date, time or datetime (a pandas Timestamp is one): its ISO form under its own tag.
        spelt = value.isoformat().encode("utf-8", "replace")
        digest.update(b"t%d:" % len(spelt) + spelt)
    elif _root(value) in ("numpy", "torch"):
        _update_array(digest, value, depth)
    elif _root(value) == "pandas" and callable(getattr(value, "tolist", None)):
        # A Series, Index or pandas array held as one value: its dtype, its shape and its items.
        _update_items(digest, b"o", value, list(value.tolist()), depth)
    elif isinstance(value, _abc.Sequence):
        # range, deque, array.array, a user's Sequence: its items in order, as a list's.
        _update(digest, list(value), depth)
    elif isinstance(value, _abc.Set):
        _update(digest, frozenset(value), depth)
    else:
        # Nothing above is decided by what methods a value happens to have: an object with an
        # item() or isoformat() of its own is not a number or a date.
        if any(hasattr(value, name) for name in ("__len__", "__iter__", "shape")):
            # A container of a kind the SDK does not know: its repr may be cut short or
            # unordered, so it cannot stand for its contents.
            raise ValueError(
                f"a row holds a {type(value).__name__}, which the SDK does not know how to read; "
                "convert it to a list or a numpy array, or key= the columns that identify a row"
            )
        if type(value).__repr__ is object.__repr__:
            # The default repr is the object's address: different on every run for the same
            # data. Refused, so the set is not recorded, rather than never matching anything.
            raise ValueError(
                f"a row holds a {type(value).__name__}, which has no value the SDK can "
                "fingerprint; pass plain values, or key= the columns that identify a row"
            )
        # Its type's qualified name with its repr: two classes that print alike are not alike.
        kind_name = f"{type(value).__module__}.{type(value).__qualname__}".encode(
            "utf-8", "replace"
        )
        text = repr(value).encode("utf-8", "replace")
        digest.update(b"r%d:" % len(kind_name) + kind_name + b"%d:" % len(text) + text)


def _root(value: Any) -> str:
    """The top-level package a value's type comes from ("numpy", "torch", "pandas", "builtins")."""
    return str(getattr(type(value), "__module__", "") or "").split(".")[0]


def _update_array(digest: Any, value: Any, depth: int) -> None:
    """A numpy or torch value: a numeric scalar as the Python number it holds, a numpy datetime
    as a date, an array as its dtype, shape and bytes, an array of objects as its items."""
    mask = getattr(value, "mask", None)
    if mask is not None and callable(getattr(value, "filled", None)):
        if not bool(getattr(mask, "any", lambda: mask)()):
            # Nothing is masked: it shows exactly what the plain array of its data shows, and is
            # that array, so wrapping the same rows in a MaskedArray does not change the set.
            _update_array(digest, value.data, depth)
            return
        # A numpy masked array: its bytes are the data under the mask, not what the row holds.
        # Item by item, a masked entry being a missing value.
        if getattr(value, "shape", None) == ():
            _update(digest, None if bool(mask) else value.tolist(), depth + 1)
            return
        _update_items(digest, b"k", value, value.tolist(), depth)
        return
    array = _array_parts(value)
    if array is not None and array[1] == ():
        kind = array[3]
        if kind in ("b", "i", "u", "f", "c"):
            # Only a NUMBER is unwrapped to the Python value it holds. A numpy datetime's
            # item() can be a bare integer (nanosecond resolution), which is not a date.
            _update(digest, value.item(), depth + 1)
            return
        if kind == "x":
            # Extended precision: item() hands back the same numpy scalar. Its dtype and the
            # digits it prints, which carry its full precision, each component as a float is
            # normalised: -0 is 0 (adding 0 clears the sign) and a NaN is the one NaN.
            parts = [value.real, value.imag] if array[0].startswith("complex") else [value]
            digits = ",".join("nan" if part != part else str(part + 0) for part in parts)
            spelling = f"{array[0]}:{digits}".encode("utf-8", "replace")
            digest.update(b"x%d:" % len(spelling) + spelling)
            return
        if kind in ("M", "m"):
            # A numpy datetime is its ISO form under the date tag (so it agrees with the
            # Python date or datetime of the same spelling); a timedelta has its own.
            spelling = str(value).encode("utf-8", "replace")
            digest.update((b"t" if kind == "M" else b"q") + b"%d:" % len(spelling) + spelling)
            return
    if array is not None and array[3] != "x":
        dtype, shape, raw, _ = array
        head = f"a{dtype}:{','.join(map(str, shape))}:{len(raw)}:".encode()
        digest.update(head + raw)
        return
    # An array of objects (its bytes are pointers) or of extended-precision numbers (its bytes
    # include padding): its items, each in its own form.
    tolist = getattr(value, "tolist", None)
    if callable(tolist):
        # An array of objects (its bytes are pointers, its repr is cut short): its items.
        listed = tolist()
        if getattr(value, "shape", None) == () and type(listed) in (bool, int, float, complex):
            # A zero-dimensional tensor numpy could not convert (bfloat16): still a numeric
            # scalar, so still the number it holds, as every other scalar is.
            _update(digest, listed, depth + 1)
            return
        if listed is not value:
            # With its dtype, as every array form carries: a tensor of a dtype numpy cannot
            # hold (bfloat16) is not the object array of the same Python numbers.
            _update_items(digest, b"o", value, listed, depth)
            return
    raise ValueError(f"a row holds a {type(value).__name__} the SDK could not read")


def _update_items(digest: Any, tag: bytes, value: Any, listed: Any, depth: int) -> None:
    """An array read item by item: its tag, its dtype AND its shape, then its items. The shape
    is not implied by the items: arrays of shape (0, 2) and (0, 3) both list as nothing."""
    shape = getattr(value, "shape", None)
    try:
        dims = ",".join(str(int(n)) for n in shape) if shape is not None else "?"
    except TypeError:
        dims = "?"
    head = f"{getattr(value, 'dtype', '')}:{dims}".encode("utf-8", "replace")
    digest.update(tag + b"%d:" % len(head) + head)
    _update(digest, listed, depth + 1)


def _canonical_hash(value: Any, depth: int = 0) -> bytes:
    """The 32-byte hash of ``value``'s canonical form (``depth``: how deep in a row it sits)."""
    digest = hashlib.sha256()
    _update(digest, value, depth)
    return digest.digest()


def _row_hash(row: Any) -> int:
    return int.from_bytes(_canonical_hash(row), "big")


def _is_dataframe(data: Any) -> bool:
    return (
        hasattr(data, "columns")
        and hasattr(data, "iloc")
        and callable(getattr(data, "itertuples", None))
    )


def _file_lines(path: Any) -> Iterator[bytes]:
    with open(path, "rb") as handle:
        for line in handle:
            yield line.rstrip(b"\r\n")


class _Labelled(list):  # type: ignore[type-arg]
    """One row built from columns: ``(label, value)`` pairs, hashed as a mapping is.

    Not a dict, because labels keep their own types and may repeat (a DataFrame may hold two
    columns of one name, a dict of columns the labels ``1`` and ``"1"``), and a dict made from
    them would silently drop a column. A row with distinct labels hashes exactly as the dict
    ``{label: value}`` does, so the same rows given as columns or as dicts are the same set.
    """


def _columns(data: Mapping[Any, Any]) -> list[tuple[Any, Any]]:
    """``[(label, column)]`` of a mapping of equal-length columns, or a ValueError."""
    columns = list(data.items())
    lengths: set[int | None] = set()
    for _, column in columns:
        if isinstance(column, (str, bytes, Mapping)) or not hasattr(column, "__len__"):
            lengths.add(None)
        else:
            lengths.add(len(column))
    if not columns or None in lengths or len(lengths) != 1:
        raise ValueError("a mapping must be columns of one length; pass the rows instead")
    return columns


def _labelled_rows(labels: list[Any], rows: Iterable[Any]) -> Iterator[Any]:
    for values in rows:
        yield _Labelled(zip(labels, values))


def _read_once(data: Any) -> bool:
    """True for an iterator or generator: reading it uses it up, so the SDK never does."""
    return hasattr(data, "__next__")


def _key_names(key: Any) -> list[Any] | None:
    """The key's column labels, or None for "every column". An empty list is an error: every row
    would be narrowed to nothing, and any two datasets of one size would match."""
    if key is None:
        return None
    # Only a LIST names several columns. Anything else is one label, a tuple included: a pandas
    # MultiIndex column is labelled by a tuple, and splitting it would name columns that are not there.
    names = list(key) if isinstance(key, list) else [key]
    if not names:
        raise ValueError("key= names no column; leave it out to fingerprint every column")
    return names


def _narrow(row: Any, names: list[Any]) -> dict[Any, Any]:
    """``row`` reduced to the ``key`` columns. A row that lacks one, or is not a mapping, is an
    error: a misspelt key that quietly hashed ``None`` for every row would give two different
    datasets of one size the same fingerprint."""
    if not isinstance(row, Mapping):
        raise ValueError(
            f"key={names!r} needs rows that are mappings (or a DataFrame); got a {type(row).__name__}"
        )
    missing = [name for name in names if name not in row]
    if missing:
        raise KeyError(
            f"key column {missing[0]!r} is not in a row (it has {sorted(map(str, row))})"
        )
    return {name: row[name] for name in names}


def _rows(data: Any, key: Any = None) -> Iterator[Any]:
    """The rows of ``data``, each narrowed to ``key`` (a column label or a list of them) when given.

    ``key`` either applies to every row or this raises: it is never quietly left out. Rows are
    produced one at a time, whatever ``data`` is, and a column's label is never turned into a
    string: it is hashed as the value it is.
    """
    names = _key_names(key)
    if _read_once(data):
        raise ValueError(
            "an iterator can be read only once, and fingerprinting it would leave nothing to "
            "train on; pass a list of the rows"
        )
    if isinstance(data, (str, os.PathLike)):
        # A path: the file's lines are its rows (a CSV's header is one of them).
        if names is not None:
            raise ValueError("key= does not apply to a file's path; pass the rows to use it")
        if not os.path.isfile(data):
            raise ValueError(f"{os.fspath(data)!r} is not a file; pass the rows or a file's path")
        yield from _file_lines(data)
        return
    if isinstance(data, (bytes, bytearray, memoryview)):
        raise ValueError("bytes are not a dataset; pass the rows or a file's path")
    if isinstance(data, Mapping):
        columns = _columns(data)
        if names is not None:
            absent = [name for name in names if name not in data]
            if absent:
                raise KeyError(f"key column {absent[0]!r} is not among the columns")
            columns = [(name, data[name]) for name in names]
        yield from _labelled_rows(
            [label for label, _ in columns], zip(*(column for _, column in columns))
        )
        return
    if _is_dataframe(data):
        frame = data
        if names is not None:
            absent = [name for name in names if name not in frame.columns]
            if absent:
                raise KeyError(f"key column {absent[0]!r} is not in the DataFrame")
            frame = frame[names]
        yield from _labelled_rows(list(frame.columns), frame.itertuples(index=False, name=None))
        return
    if hasattr(data, "to_frame") and hasattr(data, "iloc"):  # a pandas Series: its values
        if names is not None:
            raise ValueError("key= does not apply to a Series; pass the DataFrame to use it")
        yield from iter(data)
        return
    if hasattr(data, "__len__") and hasattr(data, "__getitem__"):
        source: Iterable[Any] = (data[i] for i in range(len(data)))
    else:
        source = iter(data)
    for row in source:
        yield row if names is None else _narrow(row, names)


def fingerprint(data: Any, key: Any = None) -> tuple[str, int]:
    """``(fingerprint, rows)`` of a dataset: order-independent, and sensitive to repeats.

    ``data`` is a pandas DataFrame, a list or array of rows, a dict of equal-length columns, any
    dataset with ``len`` and integer indexing (a torch ``Dataset``, a Hugging Face ``Dataset``),
    or the path of a file, whose lines are then its rows. Rows are read one at a time. ``key`` names the
    column, or (as a list) the columns, that identify a row, when hashing every column is not wanted.
    """
    total = 0
    count = 0
    for row in _rows(data, key):
        total = (total + _row_hash(row)) % _MODULUS
        count += 1
    final = hashlib.sha256(f"{SCHEME}:{count}:{total:064x}".encode()).hexdigest()
    return f"{SCHEME}:{final}", count


def _role(role: Any) -> str | None:
    text = str(role).strip().lower() if isinstance(role, str) else ""
    text = _ALIASES.get(text, text)
    return text if text in ROLES else None


def _record(role: str, data: Any, name: Any, key: Any) -> dict[str, Any]:
    value, rows = fingerprint(data, key)
    record: dict[str, Any] = {"time": time.time(), "role": role, "rows": rows, "hash": value}
    if isinstance(name, str) and name.strip():
        record["name"] = name.strip()[:MAX_NAME_LENGTH]
    return record


def log_dataset(
    data: Any, role: str = "validation", *, name: str | None = None, key: Any = None
) -> None:
    """Report a dataset this run uses: ``tm.log_dataset(val_df, role="validation")``.

    ``role`` is ``"train"``, ``"validation"`` or ``"test"``. The platform ranks the runs of an
    experiment against each other only when they report the same validation set, so call this
    once with the rows the run is scored on. ``name`` labels the set on the run page
    (``"fold 3"``, ``"2024 holdout"``). ``key`` names the column, or columns, that identify a
    row when hashing every column is not wanted (``key="sequence"``).

    Only a fingerprint of the rows, their count and the name are recorded. A later call with the
    same role replaces the earlier one. Never raises. In a run of several processes (one per
    GPU) only rank 0 records, as for ``tm.log``.
    """
    from tamarind.finetune import runtime

    if not runtime._is_main_process():
        # Before the fingerprint, which reads every row: the other ranks have nothing to add.
        return
    known = _role(role)
    if known is None:
        _note(f"not recording a dataset with role {role!r}: use one of {', '.join(ROLES)}")
        return
    try:
        record = _record(known, data, name, key)
        path = runtime.run_dir() / DATASETS_FILENAME
    except Exception as exc:  # noqa: BLE001 - reporting must never end a training run
        _note(f"could not record the {known} dataset: {exc}")
        return
    runtime._append_line(path, record)


class _TakenFrame:
    """The rows of a DataFrame at some positions, a slice at a time. Selecting them all at once
    (``frame.iloc[positions]``) builds a second frame the size of the split, which for a training
    set is most of the data again; this holds one small slice at any moment. Its rows are the
    labelled rows a whole DataFrame gives, so the same rows fingerprint the same either way."""

    SLICE = 4096

    def __init__(self, frame: Any, positions: Iterable[int]) -> None:
        self._frame = frame
        self._positions = positions

    def __iter__(self) -> Iterator[Any]:
        labels = list(self._frame.columns)
        remaining = iter(self._positions)
        while True:
            chosen = list(itertools.islice(remaining, self.SLICE))
            if not chosen:
                return
            piece = self._frame.iloc[chosen]
            yield from _labelled_rows(labels, piece.itertuples(index=False, name=None))


#: The splitter was called in a way that does not say which argument is the dataset.
NO_DATASET: Any = object()


def _whole_number_dtype(value: Any) -> bool:
    """True for a numpy, pandas or torch value whose dtype is integer or boolean. By the type's
    package, never by the mere presence of a ``dtype`` attribute."""
    root = _root(value)
    dtype = getattr(value, "dtype", None)
    if dtype is None:
        return False
    if root in ("numpy", "pandas"):
        return getattr(dtype, "kind", "") in ("i", "u", "b")
    if root == "torch":
        text = str(dtype)  # a torch dtype has no `kind`
        return "int" in text or "bool" in text
    return False


def _dimensions(value: Any) -> int | None:
    try:
        return len(value.shape)
    except Exception:  # noqa: BLE001
        return None


def _is_position(item: Any) -> bool:
    """A row position or a mask entry: a Python int or bool, or a zero-dimensional numpy or
    torch integer or boolean (what ``list(numpy_indices)`` and ``list(index_tensor)`` hold,
    neither of which is an ``int``)."""
    if isinstance(item, int):
        return True
    return _whole_number_dtype(item) and _dimensions(item) == 0


def _is_index(part: Any) -> bool:
    """True when ``part`` is a list or array of row positions (or a boolean mask), not rows."""
    if _root(part) in ("numpy", "pandas", "torch") and not _is_dataframe(part):
        return _whole_number_dtype(part) and _dimensions(part) == 1
    if isinstance(part, (list, tuple, range, set, frozenset)):
        return all(_is_position(item) for item in part)
    return False


def _is_mask_entry(item: Any) -> bool:
    """A mask entry: a Python bool, or a zero-dimensional numpy or torch boolean."""
    if isinstance(item, bool):
        return True
    if isinstance(item, int):
        return False
    dtype = getattr(item, "dtype", None)
    return getattr(dtype, "kind", "") == "b" or "bool" in str(dtype)


class _Positions:
    """The row positions an index part names, read from the part as it is, one at a time: a
    large index array or mask is never expanded into a list of Python numbers.

    A boolean mask must be as long as the dataset it is over (when the dataset says how long it
    is): a shorter one, an empty one included, is not a mask over it, and reading it as its
    prefix would record a split the script did not make. A typed array (numpy, pandas, torch) is
    a mask by its dtype, whatever it holds; a plain list is one when every entry is a bool.
    """

    def __init__(self, part: Any, dataset: Any = NO_DATASET) -> None:
        self._part = part
        if _root(part) in ("numpy", "pandas", "torch"):
            dtype = getattr(part, "dtype", None)
            self._mask = getattr(dtype, "kind", "") == "b" or "bool" in str(dtype)
        else:
            masks = sum(1 for item in part if _is_mask_entry(item))
            if 0 < masks < len(part):
                raise ValueError(
                    "row positions and mask entries are mixed in one part of the split"
                )
            self._mask = masks > 0
        if (
            self._mask
            and dataset is not NO_DATASET
            and hasattr(dataset, "__len__")
            and len(dataset) != len(part)
        ):
            raise ValueError(
                f"a boolean mask of {len(part)} entries is not a mask over {len(dataset)} rows"
            )

    def _items(self) -> Iterator[Any]:
        # A numpy or torch entry as the Python value it holds.
        for item in self._part:
            yield item if isinstance(item, int) else item.item()

    def __iter__(self) -> Iterator[int]:
        if self._mask:
            return (index for index, keep in enumerate(self._items()) if keep)
        return (int(item) for item in self._items())

    def is_empty(self) -> bool:
        """No row at all: no positions, or a mask with nothing set."""
        return not any(True for _ in self)


class _Taken:
    """The rows of a dataset at some positions, read one at a time on each pass: a dataset that
    builds each item on demand is never held whole. Not an iterator itself (it can be read
    again), so it is not mistaken for something that must not be consumed."""

    def __init__(self, dataset: Any, positions: Iterable[int]) -> None:
        self._dataset = dataset
        self._positions = positions

    def __iter__(self) -> Iterator[Any]:
        return (self._dataset[i] for i in self._positions)


def _take(dataset: Any, part: Any) -> Any:
    """The rows of ``dataset`` at the positions ``part`` names; ``part`` itself when it is rows.
    Positions are whole numbers in a list, tuple, set, range, array or tensor."""
    if not _is_index(part):
        return part
    positions = _Positions(part, dataset)
    if positions.is_empty():
        # No rows, whichever it was meant as (an empty list of positions, an empty list of
        # rows, a mask of all False): the empty set, which needs no dataset to refer to.
        return []
    if dataset is NO_DATASET:
        raise ValueError("the dataset the row positions refer to could not be told from the call")
    if _is_dataframe(dataset):
        return _TakenFrame(dataset, positions)
    return _Taken(dataset, positions)


def report_split(dataset: Any, parts: Any) -> None:
    """Record what a splitter returned for ``dataset``: ``(train, validation)`` or
    ``(train, validation, test)``, each a list of row positions, a boolean mask, or the rows
    themselves. Never raises; a shape it does not recognize is left unreported with one note.
    In a run of several processes (one per GPU) only rank 0 records, as for ``tm.log``."""
    from tamarind.finetune import runtime

    if not runtime._is_main_process():
        return
    try:
        if not isinstance(parts, (tuple, list)) or not 2 <= len(parts) <= 3:
            _note(
                "the @tm.splitter result was not (train, validation) or (train, validation, test), "
                "so no dataset was recorded; call tm.log_dataset(rows, role=...) to record one"
            )
            return
        if any(_read_once(part) for part in parts):
            # Fingerprinting would use it up, and the script that called the splitter would
            # then train on nothing. Left exactly as it was returned.
            _note(
                "a part of the @tm.splitter result is an iterator, which can be read only once, "
                "so no dataset was recorded; return lists, or call tm.log_dataset(rows, role=...)"
            )
            return
        records = [
            _record(role, _take(dataset, part), None, None) for role, part in zip(ROLES, parts)
        ]
        path = runtime.run_dir() / DATASETS_FILENAME
    except Exception as exc:  # noqa: BLE001 - reporting must never end a training run
        _note(
            f"could not record the split's datasets: {exc}; "
            "call tm.log_dataset(rows, role=...) to record them"
        )
        return
    for record in records:
        runtime._append_line(path, record)


def read_local(path: Any) -> list[dict[str, Any]]:
    """The records in a ``datasets.jsonl``, the latest of each role, in role order. For tests and
    for reading a local run; the platform has its own reader."""
    latest: dict[str, dict[str, Any]] = {}
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if isinstance(record, dict) and record.get("role") in ROLES:
                    latest[record["role"]] = record
    except OSError:
        return []
    return [latest[role] for role in ROLES if role in latest]


__all__: Sequence[str] = (
    "DATASETS_FILENAME",
    "ROLES",
    "fingerprint",
    "log_dataset",
    "read_local",
    "report_split",
)
