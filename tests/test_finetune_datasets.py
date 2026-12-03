from __future__ import annotations

import datetime
import json
from pathlib import Path

import pytest

import tamarind as tm
from tamarind.finetune import datasets, decorators, runtime


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    decorators.reset_registry()
    for name in (runtime.ENV_RUN_DIR, runtime.ENV_RANK, runtime.ENV_LOCAL_RANK):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    yield
    decorators.reset_registry()


def _recorded(tmp_path: Path) -> list[dict]:
    path = tmp_path / runtime.LOCAL_RUN_DIR / datasets.DATASETS_FILENAME
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines()]


ROWS = [
    {"sequence": "MKT", "label": 1.5},
    {"sequence": "GAV", "label": 0.25},
    {"sequence": "LLP", "label": -3.0},
]


# --- the fingerprint -------------------------------------------------------------------------


def test_the_fingerprint_ignores_row_order_and_counts_rows():
    forward, rows = datasets.fingerprint(ROWS)
    backward, _ = datasets.fingerprint(list(reversed(ROWS)))
    assert rows == 3
    assert forward == backward
    assert forward.startswith("tm1:") and len(forward) == 4 + 64


def test_the_fingerprint_ignores_key_order_within_a_row():
    flipped = [dict(reversed(list(row.items()))) for row in ROWS]
    assert datasets.fingerprint(flipped) == datasets.fingerprint(ROWS)


def test_a_changed_removed_or_added_row_changes_the_fingerprint():
    base, _ = datasets.fingerprint(ROWS)
    changed = [dict(ROWS[0], label=1.6), *ROWS[1:]]
    assert datasets.fingerprint(changed)[0] != base
    assert datasets.fingerprint(ROWS[:2])[0] != base
    assert datasets.fingerprint([*ROWS, {"sequence": "QQQ", "label": 0.0}])[0] != base


def test_a_repeated_row_is_not_the_row_once():
    # An XOR of row hashes would cancel a pair; the fingerprint must not.
    once = datasets.fingerprint([ROWS[0]])
    twice = datasets.fingerprint([ROWS[0], ROWS[0]])
    thrice = datasets.fingerprint([ROWS[0], ROWS[0], ROWS[0]])
    assert len({once[0], twice[0], thrice[0], datasets.fingerprint([])[0]}) == 4
    assert (once[1], twice[1], thrice[1]) == (1, 2, 3)


def test_values_of_different_types_or_boundaries_do_not_collide():
    pairs = [
        ([1], [1.0]),
        ([1], ["1"]),
        ([True], [1]),
        ([None], ["None"]),
        (["ab", "c"], ["a", "bc"]),
        ([["a", "b"]], ["a", "b"]),
        ([{"a": "b"}], [["a", "b"]]),
        ([b"a"], ["a"]),
    ]
    for left, right in pairs:
        assert datasets.fingerprint(left)[0] != datasets.fingerprint(right)[0], (left, right)


def test_a_mapping_is_the_same_however_it_was_built_and_its_keys_keep_their_types():
    # Keys whose str() coincide: the order they were inserted in must not show, and 1 is not "1".
    assert datasets.fingerprint([{1: "a", "1": "b"}]) == datasets.fingerprint([{"1": "b", 1: "a"}])
    assert datasets.fingerprint([{1: "a"}])[0] != datasets.fingerprint([{"1": "a"}])[0]
    assert (
        datasets.fingerprint([{1: "a", "1": "b"}])[0]
        != datasets.fingerprint([{1: "b", "1": "a"}])[0]
    )
    assert datasets.fingerprint([{None: 1}])[0] != datasets.fingerprint([{"None": 1}])[0]
    assert datasets.fingerprint([{(1, 2): "x"}])[0] != datasets.fingerprint([{"(1, 2)": "x"}])[0]


def test_keys_that_share_a_form_do_not_make_a_mapping_depend_on_its_order():
    nan = float("nan")
    # None and a NaN are both "missing", as keys as they are as values, and a dict can hold both.
    assert datasets.fingerprint([{None: "a", nan: "b"}]) == datasets.fingerprint(
        [{nan: "b", None: "a"}]
    )
    assert (
        datasets.fingerprint([{None: "a", nan: "b"}])[0]
        != datasets.fingerprint([{None: "a", nan: "c"}])[0]
    )
    assert datasets.fingerprint([{None: "a"}]) == datasets.fingerprint([{nan: "a"}])
    # A cycle through a mapping or a set member is still refused, not followed forever.
    loop: dict = {}
    loop["self"] = loop
    with pytest.raises(ValueError):
        datasets.fingerprint([loop])


def test_a_date_is_not_the_string_that_spells_it():
    import datetime as dt

    day = dt.date(2026, 1, 1)
    for text in ("t:2026-01-01", "2026-01-01"):
        assert datasets.fingerprint([day])[0] != datasets.fingerprint([text])[0]
    assert datasets.fingerprint([day]) == datasets.fingerprint([dt.date(2026, 1, 1)])
    assert datasets.fingerprint([day])[0] != datasets.fingerprint([dt.date(2026, 1, 2)])[0]
    stamp = dt.datetime(2026, 1, 1, 12, 30)
    assert (
        datasets.fingerprint([{"at": stamp}])[0]
        != datasets.fingerprint([{"at": stamp.isoformat()}])[0]
    )


def test_equal_numbers_have_one_encoding():
    assert datasets.fingerprint([-0.0]) == datasets.fingerprint([0.0])


def _nest(leaf, depth):
    value = leaf
    for _ in range(depth):
        value = [value]
    return value


def test_a_row_too_deep_to_walk_is_refused_not_approximated(tmp_path: Path):
    # Any stand-in would be wrong: a dict's repr keeps the order it was built in.
    deep_one = _nest({"a": 1, "b": 2}, 40)
    deep_other_order = _nest({"b": 2, "a": 1}, 40)
    for deep in (deep_one, deep_other_order):
        with pytest.raises(ValueError):
            datasets.fingerprint([deep])
    # Within the limit, order of construction does not show, however deep.
    assert datasets.fingerprint([_nest({"a": 1, "b": 2}, 25)]) == datasets.fingerprint(
        [_nest({"b": 2, "a": 1}, 25)]
    )
    assert datasets.fingerprint([_nest("a", 25)])[0] != datasets.fingerprint([_nest("b", 25)])[0]
    cycle: list = []
    cycle.append(cycle)
    with pytest.raises(ValueError):
        datasets.fingerprint([cycle])
    tm.log_dataset([deep_one])
    assert _recorded(tmp_path) == []


def test_a_value_with_no_form_of_its_own_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture):
    class Handle:  # its repr is its address: different on every run for the same data
        pass

    class Point:
        def __init__(self, x):
            self.x = x

        def __repr__(self):
            return f"Point({self.x})"

    with pytest.raises(ValueError):
        datasets.fingerprint([{"id": 1, "handle": Handle()}])
    assert (
        datasets.fingerprint([{"id": 1, "handle": Handle()}], key="id")[1] == 1
    )  # key= leaves it out

    class Other:  # another class that prints exactly as Point(1) does
        def __repr__(self):
            return "Point(1)"

    assert datasets.fingerprint([Point(1)])[0] != datasets.fingerprint([Other()])[0]
    assert datasets.fingerprint([Point(1)])[0] != datasets.fingerprint(["Point(1)"])[0]
    assert datasets.fingerprint([Point(1)]) == datasets.fingerprint([Point(1)])
    assert datasets.fingerprint([Point(1)])[0] != datasets.fingerprint([Point(2)])[0]
    tm.log_dataset([Handle()])
    assert _recorded(tmp_path) == []
    assert "Handle" in capsys.readouterr().err


def test_a_value_is_not_read_by_the_methods_it_happens_to_have():
    import datetime as dt

    class Dose:  # a domain object with an item() of its own
        def item(self):
            return 1

        def __repr__(self):
            return "Dose"

    class OtherDose(Dose):
        def __repr__(self):
            return "OtherDose"

    class Visit:  # ...and one with an isoformat() of its own
        def isoformat(self):
            return "2026-01-01"

        def __repr__(self):
            return "Visit"

    assert datasets.fingerprint([Dose()])[0] != datasets.fingerprint([1])[0]
    assert datasets.fingerprint([Dose()])[0] != datasets.fingerprint([OtherDose()])[0]
    assert datasets.fingerprint([Visit()])[0] != datasets.fingerprint([dt.date(2026, 1, 1)])[0]
    assert datasets.fingerprint([Visit()]) == datasets.fingerprint([Visit()])


def test_a_container_of_an_unknown_kind_is_refused_and_a_plain_sequence_is_its_items():
    import array
    from collections import deque

    class Bag:  # holds things, in no way the SDK knows how to read
        def __len__(self):
            return 2

        def __repr__(self):
            return "Bag(...)"  # says nothing about what it holds

    class Tensorish:
        shape = (2, 2)

        def __repr__(self):
            return "Tensorish(...)"

    for unknown in (Bag(), Tensorish()):
        with pytest.raises(ValueError):
            datasets.fingerprint([{"x": unknown}])
    assert datasets.fingerprint([deque([1, 2, 3])]) == datasets.fingerprint([[1, 2, 3]])
    assert datasets.fingerprint([range(3)]) == datasets.fingerprint([[0, 1, 2]])
    assert datasets.fingerprint([array.array("i", [1, 2])]) == datasets.fingerprint([[1, 2]])
    assert datasets.fingerprint([{"x": {}.keys() | {1, 2}}]) == datasets.fingerprint(
        [{"x": {2, 1}}]
    )


def test_a_nan_is_a_missing_value_and_the_same_every_time():
    assert datasets.fingerprint([float("nan")]) == datasets.fingerprint([float("nan")])
    assert datasets.fingerprint([float("nan")]) == datasets.fingerprint([None])


def test_a_set_valued_field_has_no_order():
    assert datasets.fingerprint([{"tags": {"a", "b", "c"}}]) == datasets.fingerprint(
        [{"tags": {"c", "a", "b"}}]
    )
    assert datasets.fingerprint([{"tags": {"a", "b"}}]) != datasets.fingerprint(
        [{"tags": {"a", "c"}}]
    )


def test_key_narrows_what_identifies_a_row():
    relabelled = [dict(row, label=0.0) for row in ROWS]
    assert datasets.fingerprint(ROWS)[0] != datasets.fingerprint(relabelled)[0]
    assert datasets.fingerprint(ROWS, key="sequence") == datasets.fingerprint(
        relabelled, key="sequence"
    )
    assert datasets.fingerprint(ROWS, key=["sequence", "label"]) == datasets.fingerprint(ROWS)


def test_a_key_that_does_not_apply_to_every_row_is_an_error_not_a_fingerprint():
    # A misspelt key must not hash None for every row: two different sets would then match.
    with pytest.raises(KeyError):
        datasets.fingerprint([{"sequence": "AAA"}], key="sequnce")
    with pytest.raises(KeyError):
        datasets.fingerprint(
            [{"sequence": "AAA", "label": 1}, {"sequence": "BBB"}], key=["sequence", "label"]
        )
    with pytest.raises(ValueError):
        datasets.fingerprint([("AAA", 1), ("BBB", 2)], key="sequence")
    with pytest.raises(ValueError):
        datasets.fingerprint(["AAA", "BBB"], key="sequence")
    # A row that HAS the key with a None value is not a missing key.
    assert datasets.fingerprint([{"sequence": None}], key="sequence")[1] == 1


def test_a_key_that_names_no_column_is_an_error():
    # Every row narrowed to nothing: any two datasets of one size would match.
    with pytest.raises(ValueError):
        datasets.fingerprint([{"sequence": "AAA"}], key=[])
    with pytest.raises(ValueError):
        datasets.fingerprint({"sequence": ["AAA"]}, key=[])
    # An empty tuple is one label (see below), and no row has it.
    with pytest.raises(KeyError):
        datasets.fingerprint([{"sequence": "AAA"}], key=())


def test_a_tuple_is_one_column_label_and_only_a_list_names_several():
    rows = [{("kind", "id"): "a1", "label": 1.5}, {("kind", "id"): "b2", "label": 0.25}]
    relabelled = [dict(row, label=9.0) for row in rows]
    assert datasets.fingerprint(rows, key=("kind", "id")) == datasets.fingerprint(
        relabelled, key=("kind", "id")
    )
    several = [("kind", "id"), "label"]
    assert (
        datasets.fingerprint(rows, key=several)[0]
        != datasets.fingerprint(relabelled, key=several)[0]
    )
    assert datasets.fingerprint(ROWS, key=["sequence", "label"]) == datasets.fingerprint(ROWS)
    with pytest.raises(KeyError):
        datasets.fingerprint(ROWS, key=("sequence", "label"))  # one label, which no row has
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame({("kind", "id"): ["a1", "b2"], ("kind", "score"): [1.5, 0.25]})
    other = pd.DataFrame({("kind", "id"): ["a1", "b2"], ("kind", "score"): [9.0, 9.0]})
    assert datasets.fingerprint(frame, key=[("kind", "id")]) == datasets.fingerprint(
        other, key=[("kind", "id")]
    )
    assert datasets.fingerprint(frame)[0] != datasets.fingerprint(other)[0]


def test_an_empty_key_records_nothing(tmp_path: Path):
    tm.log_dataset([{"sequence": "AAA"}], key=[])
    assert _recorded(tmp_path) == []


def test_a_key_may_be_a_label_that_is_not_a_string():
    rows = [{0: "MKT", 1: 1.5}, {0: "GAV", 1: 0.25}]
    relabelled = [{0: "MKT", 1: 9.0}, {0: "GAV", 1: 9.0}]
    assert datasets.fingerprint(rows, key=0) == datasets.fingerprint(relabelled, key=0)
    # The narrowed row keeps the label as it is: the same rows given as columns are the same set.
    assert datasets.fingerprint(rows, key=0) == datasets.fingerprint({0: ["MKT", "GAV"]})
    assert (
        datasets.fingerprint(rows, key=[0, 1])[0] != datasets.fingerprint(relabelled, key=[0, 1])[0]
    )


def test_key_does_not_apply_to_a_path(tmp_path: Path):
    path = tmp_path / "a.csv"
    path.write_text("seq,label\nMKT,1\n")
    with pytest.raises(ValueError):
        datasets.fingerprint(path, key="seq")


def test_a_misspelt_key_records_nothing(tmp_path: Path, capsys: pytest.CaptureFixture):
    tm.log_dataset([{"sequence": "AAA"}], key="sequnce")
    tm.log_dataset([{"sequence": "BBB"}], key="sequnce")
    assert _recorded(tmp_path) == []
    assert "sequnce" in capsys.readouterr().err


def test_a_dict_of_columns_is_its_rows():
    columns = {"sequence": ["MKT", "GAV", "LLP"], "label": [1.5, 0.25, -3.0]}
    assert datasets.fingerprint(columns) == datasets.fingerprint(ROWS)
    with pytest.raises(ValueError):
        datasets.fingerprint({"sequence": ["MKT"], "label": [1.0, 2.0]})


def test_column_labels_keep_their_types_and_no_column_is_dropped():
    # 1 and "1" are two columns. As str() they collided and the first was silently lost.
    base = {1: ["a", "b"], "1": ["x", "y"]}
    assert (
        datasets.fingerprint(base)[0]
        != datasets.fingerprint({1: ["CHANGED", "b"], "1": ["x", "y"]})[0]
    )
    assert (
        datasets.fingerprint(base)[0]
        != datasets.fingerprint({1: ["a", "b"], "1": ["CHANGED", "y"]})[0]
    )
    assert datasets.fingerprint(base) == datasets.fingerprint(
        [{1: "a", "1": "x"}, {1: "b", "1": "y"}]
    )
    assert datasets.fingerprint(base, key=1) == datasets.fingerprint({1: ["a", "b"]})
    with pytest.raises(KeyError):
        datasets.fingerprint(base, key="2")


def test_rows_are_read_one_at_a_time():
    class Counting:
        """A column, or a dataset, that counts how many of its items have been asked for."""

        def __init__(self, size):
            self.size, self.asked = size, 0

        def __len__(self):
            return self.size

        def __iter__(self):
            for index in range(self.size):
                self.asked += 1
                yield index

        def __getitem__(self, index):
            self.asked += 1
            return {"id": index}

    column = Counting(100000)
    rows = datasets._rows({"id": column, "twice": range(100000)})
    assert next(rows) == [("id", 0), ("twice", 0)]
    assert column.asked <= 2  # not the whole column before the first row is hashed

    dataset = Counting(100000)
    taken = datasets._take(dataset, list(range(50000)))
    assert next(iter(taken)) == {"id": 0}
    assert dataset.asked == 1


def test_a_path_is_the_files_lines(tmp_path: Path):
    first = tmp_path / "a.csv"
    second = tmp_path / "b.csv"
    first.write_text("seq,label\nMKT,1\nGAV,2\n")
    second.write_text("seq,label\r\nGAV,2\r\nMKT,1\r\n")  # other line endings, other order
    assert datasets.fingerprint(first) == datasets.fingerprint(str(second))
    assert datasets.fingerprint(first)[1] == 3
    with pytest.raises(ValueError):
        datasets.fingerprint("MKTAYIAK")  # a string that is no file is not silently its letters


def test_an_indexable_dataset_is_read_by_position():
    class Windows:
        def __len__(self):
            return 3

        def __getitem__(self, index):
            if not 0 <= index < 3:
                raise IndexError(index)
            return (ROWS[index]["sequence"], ROWS[index]["label"])

    assert datasets.fingerprint(Windows()) == datasets.fingerprint(
        [(row["sequence"], row["label"]) for row in ROWS]
    )


def test_a_dataframe_without_the_key_column_is_an_error():
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame(ROWS)
    with pytest.raises(KeyError):
        datasets.fingerprint(frame, key="sequnce")
    with pytest.raises(ValueError):
        datasets.fingerprint(frame["sequence"], key="sequence")


def test_dataframe_labels_keep_their_types_and_a_repeated_label_drops_no_column():
    pd = pytest.importorskip("pandas")
    typed = pd.DataFrame([["a", "x"], ["b", "y"]], columns=[1, "1"])
    assert datasets.fingerprint(typed) == datasets.fingerprint(
        [{1: "a", "1": "x"}, {1: "b", "1": "y"}]
    )
    changed = pd.DataFrame([["CHANGED", "x"], ["b", "y"]], columns=[1, "1"])
    assert datasets.fingerprint(typed)[0] != datasets.fingerprint(changed)[0]
    # Two columns of one name: a dict of the row would keep only the last.
    twice = pd.DataFrame([["a", "x"], ["b", "y"]], columns=["seq", "seq"])
    other = pd.DataFrame([["CHANGED", "x"], ["b", "y"]], columns=["seq", "seq"])
    assert datasets.fingerprint(twice)[0] != datasets.fingerprint(other)[0]
    assert datasets.fingerprint(twice) == datasets.fingerprint(
        twice.sample(frac=1.0, random_state=3)
    )
    assert datasets.fingerprint(pd.DataFrame(ROWS), key="sequence") == datasets.fingerprint(
        ROWS, key="sequence"
    )


def test_a_dataframe_is_its_rows_without_the_index():
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame(ROWS)
    assert datasets.fingerprint(frame) == datasets.fingerprint(ROWS)
    shuffled = frame.sample(frac=1.0, random_state=7)  # carries its old index along
    assert datasets.fingerprint(shuffled) == datasets.fingerprint(ROWS)
    assert datasets.fingerprint(frame, key="sequence") == datasets.fingerprint(ROWS, key="sequence")
    assert datasets.fingerprint(frame["sequence"]) == datasets.fingerprint(
        [row["sequence"] for row in ROWS]
    )


def test_an_array_of_objects_is_its_items_not_its_shortened_print():
    np = pytest.importorskip("numpy")
    left = np.array([{"s": "x" * i} for i in range(3000)], dtype=object)
    right = left.copy()
    right[1500] = {"s": "changed"}  # in the middle, where a large array's repr is elided
    assert datasets.fingerprint([left])[0] != datasets.fingerprint([right])[0]
    assert datasets.fingerprint([left]) == datasets.fingerprint([left.copy()])


def test_numpy_dates_and_keys_keep_their_types():
    np = pytest.importorskip("numpy")
    assert (
        datasets.fingerprint([np.datetime64("2026-01-01")])[0]
        != datasets.fingerprint(["2026-01-01"])[0]
    )
    assert datasets.fingerprint([{np.int64(1): "a"}]) == datasets.fingerprint([{1: "a"}])


def test_a_numpy_datetime_is_a_date_at_every_resolution_never_a_bare_number():
    import datetime as dt

    np = pytest.importorskip("numpy")
    nanos = np.datetime64("2026-01-01", "ns")
    assert isinstance(nanos.item(), int)  # the trap: item() gives the nanosecond count
    assert datasets.fingerprint([nanos])[0] != datasets.fingerprint([nanos.item()])[0]
    assert datasets.fingerprint([nanos])[0] != datasets.fingerprint([str(nanos)])[0]
    assert (
        datasets.fingerprint([nanos])[0]
        != datasets.fingerprint([np.datetime64("2026-01-02", "ns")])[0]
    )
    # The same day spelt the same way is the same value, numpy or not.
    assert datasets.fingerprint([np.datetime64("2026-01-01")]) == datasets.fingerprint(
        [dt.date(2026, 1, 1)]
    )
    span = np.timedelta64(5, "D")
    assert datasets.fingerprint([span])[0] != datasets.fingerprint([5])[0]
    assert datasets.fingerprint([span])[0] != datasets.fingerprint([np.datetime64("1970-01-06")])[0]


def test_complex_numbers_are_their_two_components():
    nan = float("nan")
    assert datasets.fingerprint([complex(-0.0, 0.0)]) == datasets.fingerprint([0j])
    assert datasets.fingerprint([complex(0.0, -0.0)]) == datasets.fingerprint([0j])
    assert datasets.fingerprint([complex(nan, 1)]) == datasets.fingerprint([complex(nan, 1)])
    assert datasets.fingerprint([complex(nan, 1)])[0] != datasets.fingerprint([complex(nan, 2)])[0]
    assert datasets.fingerprint([complex(1, 2)])[0] != datasets.fingerprint([complex(2, 1)])[0]
    assert datasets.fingerprint([complex(1, 0)])[0] != datasets.fingerprint([1.0])[0]
    assert datasets.fingerprint([complex(1, 2)])[0] != datasets.fingerprint([[1.0, 2.0]])[0]


def test_complex_arrays_keep_the_component_that_is_not_nan():
    np = pytest.importorskip("numpy")
    nan = float("nan")
    one = np.array([[complex(nan, 1), 1j]])
    two = np.array([[complex(nan, 2), 1j]])
    assert datasets.fingerprint(one)[0] != datasets.fingerprint(two)[0]
    assert datasets.fingerprint(one) == datasets.fingerprint(one.copy())
    assert (
        datasets.fingerprint(np.array([[complex(1, nan)]]))[0]
        != datasets.fingerprint(np.array([[complex(2, nan)]]))[0]
    )
    assert datasets.fingerprint(np.array([[complex(-0.0, -0.0), 1j]])) == datasets.fingerprint(
        np.array([[0j, 1j]])
    )
    assert datasets.fingerprint([np.complex128(complex(-0.0, 0.0))]) == datasets.fingerprint([0j])


def test_equal_numbers_inside_a_float_array_have_one_encoding():
    np = pytest.importorskip("numpy")
    assert datasets.fingerprint(np.array([[0.0, 1.5]])) == datasets.fingerprint(
        np.array([[-0.0, 1.5]])
    )
    plain = np.array([[np.nan, 1.5]])
    payload = plain.copy()
    payload.view(np.uint64)[0, 0] |= 0x1234  # the same NaN with other bits in it
    assert np.isnan(payload[0, 0]) and plain.tobytes() != payload.tobytes()
    assert datasets.fingerprint(plain) == datasets.fingerprint(payload)
    assert (
        datasets.fingerprint(np.array([[0.0, 1.5]]))[0]
        != datasets.fingerprint(np.array([[0.0, 1.6]]))[0]
    )
    assert (
        datasets.fingerprint(np.array([[0.0]], dtype="float32"))[0]
        != datasets.fingerprint(np.array([[0.0]]))[0]
    )
    assert datasets.fingerprint(np.array([[0j, 1j]])) == datasets.fingerprint(
        np.array([[complex(-0.0, -0.0), 1j]])
    )
    whole = np.array([[1, 2]])
    assert datasets.fingerprint(whole) == datasets.fingerprint(whole.copy())


def test_a_structured_record_is_its_fields_not_its_padding():
    np = pytest.importorskip("numpy")
    dtype = np.dtype([("flag", "u1"), ("value", "u8")], align=True)
    assert dtype.itemsize > 9  # there is padding between the fields

    def records(fill):
        out = np.empty(2, dtype=dtype)
        out.view("u1")[:] = fill  # whatever was in memory, padding included
        out["flag"] = [1, 0]
        out["value"] = [7, 9]
        return out

    left, right = records(0), records(255)
    assert left.tobytes() != right.tobytes()  # they differ only in the padding
    assert datasets.fingerprint(left) == datasets.fingerprint(right)
    assert datasets.fingerprint([left]) == datasets.fingerprint([right])
    changed = records(0)
    changed["value"] = [7, 10]
    assert datasets.fingerprint(left)[0] != datasets.fingerprint(changed)[0]
    assert datasets.fingerprint(left) == datasets.fingerprint(left[::-1])


def test_an_array_read_item_by_item_keeps_its_shape():
    np = pytest.importorskip("numpy")
    # Both list as nothing: only the shape tells them apart.
    assert (
        datasets.fingerprint([np.empty((0, 2), dtype=object)])[0]
        != datasets.fingerprint([np.empty((0, 3), dtype=object)])[0]
    )
    assert datasets.fingerprint([np.empty((0, 2), dtype=object)]) == datasets.fingerprint(
        [np.empty((0, 2), dtype=object)]
    )
    assert (
        datasets.fingerprint([np.ma.empty((0, 2))])[0]
        != datasets.fingerprint([np.ma.empty((0, 3))])[0]
    )
    assert (
        datasets.fingerprint([np.empty((0, 2), dtype=np.longdouble)])[0]
        != datasets.fingerprint([np.empty((0, 3), dtype=np.longdouble)])[0]
    )
    pd = pytest.importorskip("pandas")
    assert datasets.fingerprint([{"x": pd.Series([1, 2])}]) == datasets.fingerprint(
        [{"x": pd.Series([1, 2])}]
    )
    assert (
        datasets.fingerprint([{"x": pd.Series([1, 2])}])[0]
        != datasets.fingerprint([{"x": pd.Series([1, 3])}])[0]
    )


def test_a_masked_array_is_what_it_shows_not_the_data_under_its_mask():
    np = pytest.importorskip("numpy")
    shown = np.ma.array([[1, 2]], mask=[[False, False]])
    hidden = np.ma.array([[1, 2]], mask=[[False, True]])
    assert datasets.fingerprint(shown)[0] != datasets.fingerprint(hidden)[0]
    # What sits under a mask is not part of the row.
    assert datasets.fingerprint(hidden) == datasets.fingerprint(
        np.ma.array([[1, 99]], mask=[[False, True]])
    )
    assert datasets.fingerprint(shown) == datasets.fingerprint(
        np.ma.array([[1, 2]], mask=[[False, False]])
    )
    # With nothing masked it is the plain array of the same rows, however the mask is spelt.
    assert datasets.fingerprint(shown) == datasets.fingerprint(np.array([[1, 2]]))
    assert datasets.fingerprint(np.ma.array([[1, 2]], mask=False)) == datasets.fingerprint(
        np.array([[1, 2]])
    )
    assert datasets.fingerprint(np.ma.array([[1.5, -0.0]])) == datasets.fingerprint(
        np.array([[1.5, 0.0]])
    )
    assert datasets.fingerprint([np.ma.array(3)]) == datasets.fingerprint([3])
    # A masked scalar is a missing value.
    assert datasets.fingerprint([np.ma.masked]) == datasets.fingerprint([None])
    assert (
        datasets.fingerprint([{"x": np.ma.array([1.5, 2.5], mask=[True, False])}])[0]
        != datasets.fingerprint([{"x": np.ma.array([1.5, 2.5], mask=[False, False])}])[0]
    )


def test_extended_precision_zero_and_nan_are_normalised_like_any_float():
    np = pytest.importorskip("numpy")
    assert datasets.fingerprint([np.longdouble("-0")]) == datasets.fingerprint([np.longdouble("0")])
    assert datasets.fingerprint([np.longdouble("nan")]) == datasets.fingerprint(
        [np.longdouble("nan")]
    )
    assert datasets.fingerprint([np.clongdouble(complex(-0.0, -0.0))]) == datasets.fingerprint(
        [np.clongdouble(0j)]
    )
    assert (
        datasets.fingerprint([np.clongdouble(1 + 2j)])[0]
        != datasets.fingerprint([np.clongdouble(2 + 1j)])[0]
    )
    signed = np.array(["-0", "1.5"], dtype=np.longdouble)
    plain = np.array(["0", "1.5"], dtype=np.longdouble)
    assert datasets.fingerprint([signed]) == datasets.fingerprint([plain])
    assert (
        datasets.fingerprint([np.longdouble("1.1")])[0]
        != datasets.fingerprint([np.longdouble("1.2")])[0]
    )


def test_extended_precision_numbers_are_recorded_by_their_digits():
    np = pytest.importorskip("numpy")
    one = np.longdouble("1.1")
    assert type(one.item()) is type(one)  # the trap: item() does not unwrap it
    assert datasets.fingerprint([one]) == datasets.fingerprint([np.longdouble("1.1")])
    assert datasets.fingerprint([one])[0] != datasets.fingerprint([np.longdouble("1.2")])[0]
    assert datasets.fingerprint([{"x": np.clongdouble(1 + 2j)}])[1] == 1
    column = np.array(["1.1", "2.5", "3.0"], dtype=np.longdouble)
    assert datasets.fingerprint(column) == datasets.fingerprint(column[::-1])
    assert datasets.fingerprint(column)[1] == 3
    grid = np.array([["1.1", "2.5"], ["3.0", "4.0"]], dtype=np.longdouble)
    changed = grid.copy()
    changed[1, 1] = np.longdouble("4.5")
    assert datasets.fingerprint(grid)[0] != datasets.fingerprint(changed)[0]
    assert datasets.fingerprint(grid) == datasets.fingerprint(grid.copy())


def test_numpy_values_are_the_numbers_they_hold():
    np = pytest.importorskip("numpy")
    assert datasets.fingerprint(np.array([1, 2, 3])) == datasets.fingerprint([1, 2, 3])
    assert datasets.fingerprint([{"x": np.float64(0.5)}]) == datasets.fingerprint([{"x": 0.5}])
    grid = np.arange(6, dtype="int64").reshape(3, 2)
    assert datasets.fingerprint(grid) == datasets.fingerprint(grid[::-1])
    assert datasets.fingerprint(grid)[0] != datasets.fingerprint(grid.astype("int32"))[0]
    assert datasets.fingerprint(grid)[1] == 3


# --- tm.log_dataset --------------------------------------------------------------------------


def test_log_dataset_writes_one_line_and_never_the_rows(tmp_path: Path):
    tm.log_dataset(ROWS, role="validation", name="  fold 3  ")
    (record,) = _recorded(tmp_path)
    assert set(record) == {"time", "role", "rows", "hash", "name"}
    assert record["role"] == "validation"
    assert record["rows"] == 3
    assert record["hash"] == datasets.fingerprint(ROWS)[0]
    assert record["name"] == "fold 3"
    text = (tmp_path / runtime.LOCAL_RUN_DIR / datasets.DATASETS_FILENAME).read_text()
    assert "MKT" not in text


def test_log_dataset_defaults_to_validation_and_takes_the_usual_spellings(tmp_path: Path):
    tm.log_dataset(ROWS)
    tm.log_dataset(ROWS, role="val")
    tm.log_dataset(ROWS, role=" Train ")
    tm.log_dataset(ROWS, role="TEST")
    assert [record["role"] for record in _recorded(tmp_path)] == [
        "validation",
        "validation",
        "train",
        "test",
    ]


def test_an_unknown_role_is_noted_and_not_recorded(tmp_path: Path, capsys: pytest.CaptureFixture):
    tm.log_dataset(ROWS, role="holdout")
    tm.log_dataset(ROWS, role=None)  # type: ignore[arg-type]
    assert _recorded(tmp_path) == []
    assert "train, validation, test" in capsys.readouterr().err


def test_log_dataset_never_raises(tmp_path: Path, capsys: pytest.CaptureFixture):
    class Broken:
        def __len__(self):
            return 2

        def __getitem__(self, index):
            raise RuntimeError("disk gone")

    tm.log_dataset(Broken(), role="validation")
    tm.log_dataset("no-such-file.csv", role="validation")
    tm.log_dataset(ROWS, role="validation", key=object())
    assert [record["role"] for record in _recorded(tmp_path)] == []
    assert "could not record the validation dataset" in capsys.readouterr().err


def test_a_long_name_is_cut_and_a_blank_one_left_out(tmp_path: Path):
    tm.log_dataset(ROWS, name="x" * 500)
    tm.log_dataset(ROWS, name="   ")
    long, blank = _recorded(tmp_path)
    assert len(long["name"]) == datasets.MAX_NAME_LENGTH
    assert "name" not in blank


def test_the_latest_record_of_a_role_stands_when_read_back(tmp_path: Path):
    tm.log_dataset(ROWS[:1], role="validation")
    tm.log_dataset(ROWS, role="train")
    tm.log_dataset(ROWS[:2], role="validation")
    path = tmp_path / runtime.LOCAL_RUN_DIR / datasets.DATASETS_FILENAME
    with path.open("a") as handle:
        handle.write("not json\n")
    train, validation = datasets.read_local(path)
    assert (train["role"], train["rows"]) == ("train", 3)
    assert (validation["role"], validation["rows"]) == ("validation", 2)
    assert datasets.read_local(tmp_path / "missing.jsonl") == []


def test_on_the_platform_the_record_goes_to_the_run_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    out = tmp_path / "out"
    monkeypatch.setenv(runtime.ENV_RUN_DIR, str(out))
    tm.log_dataset(ROWS)
    assert (out / datasets.DATASETS_FILENAME).exists()


# --- several processes, one per GPU -----------------------------------------------------------


@pytest.mark.parametrize("variable", [runtime.ENV_RANK, runtime.ENV_LOCAL_RANK])
def test_only_rank_zero_records_a_dataset(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture,
    variable: str,
):
    fingerprinted = []
    real = datasets.fingerprint
    monkeypatch.setattr(
        datasets, "fingerprint", lambda *a, **k: fingerprinted.append(1) or real(*a, **k)
    )
    monkeypatch.setenv(variable, "1")
    tm.log_dataset(ROWS, role="train")
    tm.log_dataset(ROWS, role="nonsense")
    assert not (tmp_path / runtime.LOCAL_RUN_DIR).exists()
    # Nothing read and nothing said: rank 0 hashes the rows and reports a bad role, once.
    assert fingerprinted == []
    assert capsys.readouterr().err == ""
    monkeypatch.setenv(variable, "0")
    tm.log_dataset(ROWS, role="train")
    assert [record["role"] for record in _recorded(tmp_path)] == ["train"]


@pytest.mark.parametrize("variable", [runtime.ENV_RANK, runtime.ENV_LOCAL_RANK])
def test_only_rank_zero_records_a_split_and_every_rank_gets_its_result(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, variable: str
):
    @tm.splitter
    def split(dataset):
        return [0, 2], [1]

    monkeypatch.setenv(variable, "1")
    assert split(ROWS) == ([0, 2], [1])
    assert not (tmp_path / runtime.LOCAL_RUN_DIR).exists()
    monkeypatch.setenv(variable, "0")
    assert split(ROWS) == ([0, 2], [1])
    assert [record["role"] for record in _recorded(tmp_path)] == ["train", "validation"]


# --- @tm.splitter ----------------------------------------------------------------------------


def test_a_splitter_records_what_it_returned_and_returns_it_unchanged(tmp_path: Path):
    @tm.splitter
    def split(dataset):
        return [0, 2], [1]

    assert split(ROWS) == ([0, 2], [1])
    train, validation = _recorded(tmp_path)
    assert (train["role"], train["rows"]) == ("train", 2)
    assert train["hash"] == datasets.fingerprint([ROWS[0], ROWS[2]])[0]
    assert (validation["role"], validation["rows"]) == ("validation", 1)
    assert validation["hash"] == datasets.fingerprint([ROWS[1]])[0]
    assert split.__name__ == "split"
    assert decorators.registered("splitter")["target"] is split


def test_a_splitter_with_a_test_part_records_all_three(tmp_path: Path):
    @tm.splitter()
    def split(dataset, seed=0):
        return (0,), (1,), (2,)

    split(ROWS, seed=3)
    assert [record["role"] for record in _recorded(tmp_path)] == ["train", "validation", "test"]


def test_a_splitter_may_return_the_rows_themselves_or_a_mask(tmp_path: Path):
    @tm.splitter
    def by_rows(dataset):
        return dataset[:2], dataset[2:]

    @tm.splitter
    def by_mask(dataset):
        return [True, True, False], [False, False, True]

    by_rows(ROWS)
    by_mask(dataset=ROWS)
    first_train, first_val, second_train, second_val = _recorded(tmp_path)
    assert first_train["hash"] == second_train["hash"] == datasets.fingerprint(ROWS[:2])[0]
    assert first_val["hash"] == second_val["hash"] == datasets.fingerprint(ROWS[2:])[0]


def test_the_same_split_in_another_order_is_the_same_validation_set(tmp_path: Path):
    @tm.splitter
    def split(dataset, order):
        return order[:1], order[1:]

    split(ROWS, [0, 1, 2])
    split(ROWS, [0, 2, 1])
    _, first, _, second = _recorded(tmp_path)
    assert first["hash"] == second["hash"]


def test_the_dataset_is_the_first_parameter_however_it_is_passed(tmp_path: Path):
    @tm.splitter
    def split(dataset, seed=0):
        return [0, 2], [1]

    split(ROWS, 3)
    split(ROWS, seed=3)
    split(dataset=ROWS, seed=3)
    split(seed=3, dataset=ROWS)  # the seed is written first: it is still not the dataset
    records = _recorded(tmp_path)
    assert [record["role"] for record in records] == ["train", "validation"] * 4
    assert {record["hash"] for record in records[0::2]} == {
        datasets.fingerprint([ROWS[0], ROWS[2]])[0]
    }
    assert {record["hash"] for record in records[1::2]} == {datasets.fingerprint([ROWS[1]])[0]}


def test_positions_with_no_dataset_to_refer_to_are_not_recorded(
    tmp_path: Path, capsys: pytest.CaptureFixture
):
    @tm.splitter
    def split(dataset=ROWS, seed=0):
        return [0, 2], [1]

    assert split(seed=3) == (
        [0, 2],
        [1],
    )  # the dataset took its default: the call does not carry it
    assert _recorded(tmp_path) == []
    assert "tm.log_dataset" in capsys.readouterr().err


def test_an_empty_part_needs_no_dataset_and_does_not_stop_the_others(tmp_path: Path):
    @tm.splitter
    def split():  # no dataset at all: the parts are the rows themselves
        return [], ROWS[:2], ROWS[2:]

    @tm.splitter
    def by_mask(dataset):
        return [False, False, False], [True, True, True]

    split()
    by_mask(ROWS)
    train, validation, test, mask_train, mask_validation = _recorded(tmp_path)
    assert (train["rows"], train["hash"]) == (0, datasets.fingerprint([])[0])
    assert validation["hash"] == datasets.fingerprint(ROWS[:2])[0]
    assert test["hash"] == datasets.fingerprint(ROWS[2:])[0]
    assert (mask_train["rows"], mask_train["hash"]) == (0, datasets.fingerprint([])[0])
    assert mask_validation["hash"] == datasets.fingerprint(ROWS)[0]


def test_rows_need_no_dataset_to_refer_to(tmp_path: Path):
    @tm.splitter
    def split(seed=0):
        return ROWS[:2], ROWS[2:]

    split(seed=3)
    train, validation = _recorded(tmp_path)
    assert train["hash"] == datasets.fingerprint(ROWS[:2])[0]
    assert validation["hash"] == datasets.fingerprint(ROWS[2:])[0]


def test_numpy_integers_in_a_plain_list_are_positions_not_rows(tmp_path: Path):
    np = pytest.importorskip("numpy")
    other = [
        dict(row, sequence=row["sequence"].lower()) for row in ROWS
    ]  # another dataset, same size

    @tm.splitter
    def split(dataset):
        index = np.array([0, 2, 1])
        return list(index[:2]), list(index[2:])  # numpy.int64 items: not `int`

    @tm.splitter
    def split_by_mask(dataset):
        mask = np.array([True, False, True])
        return list(mask), list(~mask)

    split(ROWS)
    split(other)
    split_by_mask(ROWS)
    first_train, first_val, other_train, other_val, mask_train, mask_val = _recorded(tmp_path)
    assert first_train["hash"] == mask_train["hash"] == datasets.fingerprint([ROWS[0], ROWS[2]])[0]
    assert first_val["hash"] == mask_val["hash"] == datasets.fingerprint([ROWS[1]])[0]
    # The same positions over different data are different sets: the rows were hashed, not the numbers.
    assert other_val["hash"] == datasets.fingerprint([other[1]])[0] != first_val["hash"]


class _TensorScalar:
    """A zero-dimensional torch tensor, as far as the SDK looks at one: a dtype with no `kind`."""

    class _Dtype:
        def __init__(self, name):
            self.name = name

        def __str__(self):
            return self.name

    __module__ = "torch"  # recognised by where its type comes from, as a real tensor is

    def __init__(self, value):
        self.value = value
        self.dtype = self._Dtype("torch.bool" if isinstance(value, bool) else "torch.int64")
        self.shape = ()

    def item(self):
        return self.value


def test_a_tensor_numpy_cannot_hold_keeps_its_dtype():
    class Tensor:  # a torch tensor of a dtype with no numpy equivalent
        __module__ = "torch"

        def __init__(self, values, dtype):
            self.values, self.dtype, self.shape = values, dtype, (len(values),)

        def detach(self):
            return self

        def cpu(self):
            return self

        def numpy(self):
            raise TypeError("Got unsupported ScalarType BFloat16")

        def tolist(self):
            return list(self.values)

    half = Tensor([1.0, 2.0], "torch.bfloat16")
    assert datasets.fingerprint([half]) == datasets.fingerprint(
        [Tensor([1.0, 2.0], "torch.bfloat16")]
    )
    assert (
        datasets.fingerprint([half])[0]
        != datasets.fingerprint([Tensor([1.0, 2.0], "torch.other16")])[0]
    )
    assert (
        datasets.fingerprint([half])[0]
        != datasets.fingerprint([Tensor([1.0, 2.5], "torch.bfloat16")])[0]
    )
    assert datasets.fingerprint([half])[0] != datasets.fingerprint([[1.0, 2.0]])[0]
    # Zero-dimensional, it is the number it holds, as any scalar is: no array form, no dtype.
    scalar = Tensor([2.5], "torch.bfloat16")
    scalar.shape = ()
    scalar.tolist = lambda: 2.5
    assert datasets.fingerprint([scalar]) == datasets.fingerprint([2.5])
    assert datasets.fingerprint([{"x": scalar}]) == datasets.fingerprint([{"x": 2.5}])
    np = pytest.importorskip("numpy")
    assert (
        datasets.fingerprint([half])[0]
        != datasets.fingerprint([np.array([1.0, 2.0], dtype=object)])[0]
    )


def test_zero_dimensional_tensors_in_a_plain_list_are_positions(tmp_path: Path):
    other = [dict(row, sequence=row["sequence"].lower()) for row in ROWS]

    @tm.splitter
    def split(dataset):  # what `list(torch.tensor([0, 2]))` holds
        return [_TensorScalar(0), _TensorScalar(2)], [_TensorScalar(1)]

    @tm.splitter
    def split_by_mask(dataset):
        return [_TensorScalar(True), _TensorScalar(False), _TensorScalar(True)], [
            _TensorScalar(False),
            _TensorScalar(True),
            _TensorScalar(False),
        ]

    split(ROWS)
    split(other)
    split_by_mask(ROWS)
    first_train, first_val, _, other_val, mask_train, mask_val = _recorded(tmp_path)
    assert first_train["hash"] == mask_train["hash"] == datasets.fingerprint([ROWS[0], ROWS[2]])[0]
    assert first_val["hash"] == mask_val["hash"] == datasets.fingerprint([ROWS[1]])[0]
    assert other_val["hash"] == datasets.fingerprint([other[1]])[0] != first_val["hash"]


def test_an_object_that_merely_has_a_dtype_is_a_row_not_a_position(tmp_path: Path):
    class Reading:  # a row object of the user's own, with a dtype attribute
        dtype = "int64"

        def __init__(self, value):
            self.value = value

        def item(self):
            return self.value

        def __repr__(self):
            return f"Reading({self.value})"

    @tm.splitter
    def split(dataset):
        return [Reading(0), Reading(2)], [Reading(1)]

    split(ROWS)
    train, validation = _recorded(tmp_path)
    # Hashed as the rows they are, not used to pick rows out of ROWS.
    assert train["hash"] == datasets.fingerprint([Reading(0), Reading(2)])[0]
    assert validation["hash"] != datasets.fingerprint([ROWS[1]])[0]


def test_positions_in_a_set_are_positions(tmp_path: Path):
    other = [dict(row, sequence=row["sequence"].lower()) for row in ROWS]

    @tm.splitter
    def by_set(dataset):
        return {0, 2}, frozenset({1})

    by_set(ROWS)
    by_set(other)
    train, validation, _, other_val = _recorded(tmp_path)
    assert train["hash"] == datasets.fingerprint([ROWS[0], ROWS[2]])[0]
    assert validation["hash"] == datasets.fingerprint([ROWS[1]])[0]
    assert other_val["hash"] != validation["hash"]


def test_an_iterator_is_never_used_up(tmp_path: Path, capsys: pytest.CaptureFixture):
    # Reading it to fingerprint it would hand the script back an empty split.
    @tm.splitter
    def by_iterators(dataset):
        return iter([0, 2]), (i for i in [1])

    @tm.splitter
    def one_iterator(dataset):
        return [0, 2], iter(dataset[1:2])

    train, validation = by_iterators(ROWS)
    assert (list(train), list(validation)) == ([0, 2], [1])
    train, validation = one_iterator(ROWS)
    assert (train, list(validation)) == ([0, 2], [ROWS[1]])
    assert _recorded(tmp_path) == []
    assert "read only once" in capsys.readouterr().err

    rows = iter(ROWS)
    tm.log_dataset(rows, role="validation")
    tm.log_dataset((row for row in ROWS), role="train")
    assert list(rows) == ROWS  # untouched
    assert _recorded(tmp_path) == []
    with pytest.raises(ValueError):
        datasets.fingerprint(iter(ROWS))


def test_a_mask_of_the_wrong_length_is_not_a_mask_over_the_dataset(
    tmp_path: Path, capsys: pytest.CaptureFixture
):
    @tm.splitter
    def short(dataset):
        return [True, False], [False, True]  # two entries over three rows

    @tm.splitter
    def short_and_empty(dataset):
        return [False, False], [True, True, True]

    @tm.splitter
    def exact(dataset):
        return [True, False, True], [False, True, False]

    short(ROWS)
    short_and_empty(ROWS)
    assert _recorded(tmp_path) == []
    assert "not a mask over 3 rows" in capsys.readouterr().err
    exact(ROWS)
    train, validation = _recorded(tmp_path)
    assert train["hash"] == datasets.fingerprint([ROWS[0], ROWS[2]])[0]
    assert validation["hash"] == datasets.fingerprint([ROWS[1]])[0]


def test_an_empty_typed_mask_over_a_dataset_with_rows_is_not_a_mask_over_it(tmp_path: Path):
    np = pytest.importorskip("numpy")

    @tm.splitter
    def split(dataset):
        return np.array([], dtype=bool), np.array([True, True, True])

    split(ROWS)
    assert _recorded(tmp_path) == []  # a mask of no entries is not "nothing selected" of three rows

    @tm.splitter
    def over_nothing(dataset):
        return np.array([], dtype=bool), np.array([], dtype=bool)

    over_nothing([])
    train, validation = _recorded(tmp_path)
    assert train["rows"] == validation["rows"] == 0
    # A plain empty list is no positions, as before.
    with pytest.raises(ValueError):
        datasets._take(ROWS, np.array([], dtype=bool))
    assert list(datasets._take(ROWS, [])) == []
    assert list(datasets._take(ROWS, np.array([], dtype=int))) == []


def test_a_large_index_array_is_read_as_it_is_not_copied_into_a_list():
    np = pytest.importorskip("numpy")

    class Dataset:
        asked = 0

        def __len__(self):
            return 200000

        def __getitem__(self, index):
            Dataset.asked += 1
            return {"id": int(index)}

    index = np.arange(200000)
    mask = np.zeros(200000, dtype=bool)
    mask[[5, 70000, 199999]] = True
    for part in (index, mask):
        assert not callable(getattr(datasets._take(Dataset(), part), "tolist", None))
    # The first row is produced after one item of the dataset, not after the whole index is expanded.
    Dataset.asked = 0
    assert next(iter(datasets._take(Dataset(), index))) == {"id": 0}
    assert Dataset.asked == 1
    assert [row["id"] for row in datasets._take(Dataset(), mask)] == [5, 70000, 199999]
    assert datasets.fingerprint(datasets._take(Dataset(), mask)) == datasets.fingerprint(
        [{"id": 5}, {"id": 70000}, {"id": 199999}]
    )

    # The index itself is read as it goes: nothing asks for it whole.

    class Index:  # an index array, as far as the SDK looks at one, that counts what is read of it
        __module__ = "numpy"
        shape = (100000,)
        read = 0

        class dtype:  # noqa: N801 - numpy's name for it
            kind = "i"

        def __len__(self):
            return 100000

        def __iter__(self):
            for position in range(100000):
                Index.read += 1
                yield position

        def tolist(self):
            raise AssertionError("the whole index was expanded into a list")

    taken = datasets._take(Dataset(), Index())
    Index.read = 0
    assert next(iter(taken)) == {"id": 0}
    assert Index.read == 1


def test_positions_and_mask_entries_mixed_in_one_part_are_not_recorded(tmp_path: Path):
    @tm.splitter
    def split(dataset):
        return [0, True], [1]

    split(ROWS)
    assert _recorded(tmp_path) == []


def test_rows_taken_from_a_dataframe_are_read_a_slice_at_a_time(monkeypatch: pytest.MonkeyPatch):
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame(
        {"sequence": [f"S{i}" for i in range(50)], "label": [float(i) for i in range(50)]}
    )
    positions = [7, 3, 3, 41, 0, 49, 12, 20, 21, 22, 8]
    monkeypatch.setattr(datasets._TakenFrame, "SLICE", 4)
    sizes = []
    original = type(frame).iloc.fget

    class Watching:
        def __init__(self, inner):
            self._inner = inner

        def __getitem__(self, key):
            if isinstance(
                key, list
            ):  # a selection of row positions (pandas reads columns through iloc too)
                sizes.append(len(key))
            return self._inner[key]

    monkeypatch.setattr(type(frame), "iloc", property(lambda self: Watching(original(self))))
    taken = datasets._take(frame, positions)
    got = datasets.fingerprint(taken)
    # Never more than one slice selected at a time, and every position selected once.
    assert max(sizes) == 4 and sum(sizes) == len(positions)
    monkeypatch.undo()
    # The same rows, repeats included, as selecting them all at once or giving them as dicts.
    assert got == datasets.fingerprint(frame.iloc[positions])
    assert got == datasets.fingerprint(
        [{"sequence": f"S{i}", "label": float(i)} for i in positions]
    )
    assert got[1] == len(positions)
    assert datasets.fingerprint(datasets._take(frame, [])) == datasets.fingerprint([])
    with pytest.raises(IndexError):
        datasets.fingerprint(datasets._take(frame, [0, 99]))


def test_a_splitter_over_a_dataframe_takes_positions(tmp_path: Path):
    pd = pytest.importorskip("pandas")
    np = pytest.importorskip("numpy")
    frame = pd.DataFrame(ROWS, index=["x", "y", "z"])

    @tm.splitter
    def split(dataset):
        return np.array([0, 1]), np.array([2])

    split(frame)
    train, validation = _recorded(tmp_path)
    assert train["hash"] == datasets.fingerprint(ROWS[:2])[0]
    assert validation["hash"] == datasets.fingerprint(ROWS[2:])[0]


def test_a_splitter_result_of_another_shape_is_returned_and_not_recorded(
    tmp_path: Path, capsys: pytest.CaptureFixture
):
    @tm.splitter
    def odd(dataset):
        return {"train": [0], "validation": [1]}

    @tm.splitter
    def out_of_range(dataset):
        return [0], [99]

    assert odd(ROWS) == {"train": [0], "validation": [1]}
    assert out_of_range(ROWS) == ([0], [99])
    assert _recorded(tmp_path) == []
    err = capsys.readouterr().err
    assert "tm.log_dataset" in err


def test_a_splitter_that_raises_still_raises_and_records_nothing(tmp_path: Path):
    @tm.splitter
    def split(dataset):
        raise KeyError("no column")

    with pytest.raises(KeyError):
        split(ROWS)
    assert _recorded(tmp_path) == []


def test_log_dataset_is_exported_from_the_package():
    assert tm.log_dataset is datasets.log_dataset
    assert "log_dataset" in dir(tm)


# Fingerprints of fixed data under scheme tm1, as first released. They are what two runs are matched
# by, across machines, Python versions and library versions, for as long as the scheme is tm1: a
# change to any of these is a change of scheme (a new prefix), never a quiet edit to the expected
# value. CI runs this on every supported Python, which resolve to different numpy and pandas.
_PINNED_ROWS = [
    {"smiles": "CCO", "y": 0.5, "n": 3, "ok": True, "tag": None},
    {"smiles": "c1ccccc1", "y": -1.25, "n": 7, "ok": False, "tag": "aromatic"},
]
_PINNED_ROWS_FINGERPRINT = "tm1:ed15f44ddd6ef71438560925a5c47b702c4ba679f60ad994c07d97cbd34562fb"


def test_the_fingerprint_of_plain_rows_is_pinned() -> None:
    assert datasets.fingerprint(_PINNED_ROWS) == (_PINNED_ROWS_FINGERPRINT, 2)
    columns = {name: [row[name] for row in _PINNED_ROWS] for name in _PINNED_ROWS[0]}
    assert datasets.fingerprint(columns) == (_PINNED_ROWS_FINGERPRINT, 2)
    assert datasets.fingerprint(
        [{"when": datetime.date(2026, 1, 2), "v": 1}, {"when": datetime.date(2026, 3, 4), "v": 2}]
    ) == (
        "tm1:fc2e9426d7edd6a3e66f918a93e86774f9e2c06f4bdaf9145320aad8d2242d1b",
        2,
    )


def test_the_fingerprint_of_arrays_is_pinned_across_numpy_versions() -> None:
    np = pytest.importorskip("numpy")
    floats = np.array([[0.5, -1.25, float("nan")], [0.0, -0.0, 3.0]], dtype="float32")
    assert datasets.fingerprint(floats) == (
        "tm1:d0611a59421c7be86e6cfed3501638dcde01b648cdeedb8f2e71a0045676c261",
        2,
    )
    assert datasets.fingerprint(np.arange(12, dtype="int64").reshape(4, 3)) == (
        "tm1:b419f4a9a86a15c7e98e0ce59f4556674ed3f0be16cfc6f183301d088f09a08b",
        4,
    )


def test_the_fingerprint_of_a_frame_is_pinned_across_pandas_versions() -> None:
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame(_PINNED_ROWS)
    # A frame is its rows: the same value as the plain rows it was made from.
    assert datasets.fingerprint(frame) == (_PINNED_ROWS_FINGERPRINT, 2)
    assert datasets.fingerprint(frame, key="smiles") == (
        "tm1:61de2c3eb75508c1cbc4f4663cbbf6c16eb138989b2517925e52af3622055add",
        2,
    )
    dates = pd.DataFrame({"when": pd.to_datetime(["2026-01-02", "2026-03-04"]), "v": [1, 2]})
    assert datasets.fingerprint(dates) == (
        "tm1:61f0d0d12b27c0a273c04b7a1c38532a434ac0469006f5a1382e05518c9d70fd",
        2,
    )


def test_ci_runs_the_array_and_frame_tests() -> None:
    """The numpy and pandas tests above skip themselves where the library is missing, which is
    right on a laptop and wrong on CI: there a missing library would mean none of them ran, and
    nothing would say so. Both are development dependencies, so on CI they must import."""
    import importlib.util
    import os

    if not os.environ.get("CI"):
        pytest.skip("only enforced on CI")
    missing = [name for name in ("numpy", "pandas") if importlib.util.find_spec(name) is None]
    assert not missing, f"not installed on CI, so their tests were skipped: {missing}"
