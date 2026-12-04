"""tm.metrics, tm.splits and tm.checks: nothing beyond the standard library."""

from __future__ import annotations

import math
import subprocess
import sys

import pytest

import tamarind as tm

MODULES = ["checks", "metrics", "splits"]


def test_import_tamarind_loads_no_utility():
    code = (
        "import sys, tamarind\n"
        "print([name for name in ('tamarind.metrics', 'tamarind.splits', 'tamarind.checks') "
        "if name in sys.modules])"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert done.stdout.strip() == "[]"


def test_every_utility_module_resolves_on_first_use():
    for name in MODULES:
        assert getattr(tm, name).__name__ == f"tamarind.{name}"
        assert name in dir(tm)


def test_the_utilities_import_only_the_standard_library():
    code = (
        "import sys, tamarind\n"
        "before = set(sys.modules)\n"
        "import tamarind.metrics, tamarind.splits, tamarind.checks\n"
        "new = {name.split('.')[0] for name in set(sys.modules) - before}\n"
        "print(sorted(new - set(sys.stdlib_module_names) - {'tamarind'}))"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert done.stdout.strip() == "[]"


def test_every_exported_name_and_direction_exists():
    for name in tm.metrics.__all__:
        assert hasattr(tm.metrics, name), name
    assert set(tm.metrics.DIRECTIONS) <= set(tm.metrics.__all__)
    assert set(tm.metrics.DIRECTIONS.values()) == {"max", "min"}
    assert tm.metrics.DIRECTIONS["perplexity"] == "min" and tm.metrics.DIRECTIONS["fpr"] == "min"
    assert tm.metrics.DIRECTIONS["sequence_recovery"] == "max"


# ---- metrics ---------------------------------------------------------------------------------------

PREDICTIONS = [0.1, 0.4, 0.35, 0.8, 0.7, 0.2]
TRUTHS = [1.0, 2.0, 2.5, 4.0, 3.0, 1.5]


def test_regression_statistics_against_hand_values():
    assert tm.metrics.spearman([1, 2, 3, 4], [10, 30, 20, 40]) == pytest.approx(0.8)
    assert tm.metrics.mae([1, 2, 3], [2, 2, 5]) == pytest.approx(1.0)
    assert tm.metrics.rmse([1, 2, 3], [2, 2, 5]) == pytest.approx(math.sqrt(5 / 3))
    assert tm.metrics.pearson(PREDICTIONS, TRUTHS) == pytest.approx(0.958694, abs=1e-5)


@pytest.mark.parametrize("name", ["regression", "classification", "screening"])
def test_metric_bundle_accepts_one_shot_inputs(name):
    bundle = getattr(tm.metrics, name)
    scores = [0.1, 0.8, 0.4, 0.3]
    truths = [0, 1, 1, 0]
    assert bundle(iter(scores), iter(truths)) == bundle(scores, truths)


def test_an_undefined_statistic_is_none_not_nan():
    assert tm.metrics.spearman([1, 1, 1], [1, 2, 3]) is None
    assert tm.metrics.pearson([1, 2], [1, 2]) is None  # the benchmarks need 3 rows for a correlation
    assert tm.metrics.auroc([0.1, 0.2], [1, 1]) is None


def test_class_metrics_leave_out_rows_missing_a_label_as_the_benchmarks_do():
    # counted as negatives, the missing labels would make these defined, or change them
    assert tm.metrics.auroc([0.9, 0.1], [1, None]) is None
    assert tm.metrics.auprc([0.9, 0.1, 0.2], [1, float("nan"), 1]) is None
    assert tm.metrics.hit_rate([0.9, 0.8, 0.1], [None, 1, 0], top_fraction=0.34) == pytest.approx(1.0)
    assert tm.metrics.confusion([1, 1, None], [1, None, 0]) == {"tp": 1, "fp": 0, "fn": 0, "tn": 0}
    assert tm.metrics.accuracy([1, 0], [1, None]) == pytest.approx(1.0)
    got = tm.metrics.classification([0.9, 0.8], [1, None])  # as a negative, 0.8 would be a false positive
    assert got["auroc"] is None and got["accuracy"] == pytest.approx(1.0) and got["precision"] == pytest.approx(1.0)


def test_ndcg_does_not_depend_on_the_order_of_tied_predictions():
    # tied rows share places 1 and 2: each gets the mean gain, as scikit-learn's ndcg_score does
    shared = (1 + 1 / math.log2(3)) / 2
    assert tm.metrics.ndcg([1, 1], [0, 1]) == pytest.approx(shared)
    assert tm.metrics.ndcg([1, 1], [1, 0]) == pytest.approx(shared)
    assert tm.metrics.ndcg([3, 2, 1], [0, 4, 5], k=1) == pytest.approx(0.0)  # the top pick has no gain
    assert tm.metrics.ndcg([3, 2, 1], [0, 4, 5]) == pytest.approx(
        (4 / math.log2(3) + 5 / 2) / (5 + 4 / math.log2(3))
    )


def test_rows_tied_at_the_top_fraction_cutoff_share_its_places():
    # top half is 2 rows: the 0.9 positive, then one place shared by a positive and a negative at 0.5
    assert tm.metrics.hit_rate([0.9, 0.5, 0.5, 0.1], [1, 1, 0, 0], top_fraction=0.5) == pytest.approx(0.75)


def test_auroc_counts_a_tie_as_half():
    assert tm.metrics.auroc([0.9, 0.5, 0.5, 0.1], [1, 1, 0, 0]) == pytest.approx(0.875)


def test_rows_without_a_value_are_left_out():
    assert tm.metrics.mae([1, None, 3], [2, 5, float("nan")]) == pytest.approx(1.0)


def test_rank_statistics_with_ties():
    assert tm.metrics.kendall([1, 2, 2, 3, 4, 4], [1, 3, 2, 2, 5, 5]) == pytest.approx(10 / 13)


def test_a_column_is_one_value_per_row_and_a_table_is_refused():
    assert tm.metrics.mae([[1.0], [2.0]], [1.0, 4.0]) == pytest.approx(1.0)
    with pytest.raises(ValueError, match="one value per row"):
        tm.metrics.mae([[1.0, 2.0], [3.0, 4.0]], [1.0, 2.0])
    with pytest.raises(ValueError, match="3 predictions for 2 truths"):
        tm.metrics.mae([1, 2, 3], [1, 2])


def test_sequence_metrics():
    assert tm.metrics.identity("ACDE", "ACDF") == pytest.approx(0.75)
    assert tm.metrics.identity("ACDE", "ACE") == pytest.approx(0.75)  # aligned, one gap
    # unequal lengths: the one best alignment (match 1, mismatch 0, gap -1), as Biopython's aligner finds it
    assert tm.metrics.identity("EEACCAE", "ADC") == pytest.approx(2 / 7)
    assert tm.metrics.identity("DDADAE", "DADCCCD") == pytest.approx(2 / 7)
    assert tm.metrics.mutations("AKDE", "ACDE") == ["C2K"]
    assert tm.metrics.sequence_recovery("AKDE", "ACDE", mask=[1, 2]) == pytest.approx(0.5)
    assert tm.metrics.perplexity([math.log(0.5)] * 3) == pytest.approx(2.0)
    assert tm.metrics.diversity(["AAAA", "AAAC"]) == pytest.approx(0.25)
    assert tm.metrics.novelty(["AAAC"], ["AAAA", "CCCC"]) == pytest.approx(0.25)


def test_bundles_return_only_what_is_asked_and_refuse_unknown_names():
    assert set(tm.metrics.regression(PREDICTIONS, TRUTHS, only=["spearman", "rmse"])) == {"spearman", "rmse"}
    with pytest.raises(ValueError, match="unknown metrics"):
        tm.metrics.regression(PREDICTIONS, TRUTHS, only=["spearmen"])
    scores, truths = [0.9, 0.8, 0.3, 0.1], [1, 0, 1, 0]
    got = tm.metrics.classification(scores, truths, threshold=0.5)
    assert got["accuracy"] == pytest.approx(0.5) and got["auroc"] == pytest.approx(0.75)
    assert tm.metrics.screening(scores, truths, top_fraction=0.25)["hit_rate"] == pytest.approx(1.0)


# The benchmark backend's values (tamarind-website benchmarks/domain/metrics.py at 4dfb4588cd).
NAN = float("nan")
PARITY_PREDICTIONS = [0.1, 0.4, 0.35, 0.8, 0.7, 0.2, 0.4, NAN, 0.9, 0.05, 0.6, 0.3]
PARITY_TRUTHS = [1.0, 2.0, 2.5, 4.0, 3.0, 1.5, 2.0, 3.3, 3.8, 0.5, 2.0, 2.2]
PARITY_SCORES = [0.9, 0.2, 0.75, 0.6, 0.1, 0.4, 0.6, 0.85, 0.3, 0.05, 0.5, 0.7]
PARITY_LABELS = ["y", "n", "y", "y", "n", "n", "y", "y", "n", "n", "y", "n"]
PARITY_CALLED = ["y", "n", "n", "y", "y", "n", "y", "y", "n", "n", "y", "y"]
BENCHMARK = {
    "abs_error": 1.790909090909,
    "accuracy": 0.75,
    "auprc": 0.920634920635,
    "auroc": 0.916666666667,
    "balanced_accuracy": 0.916666666667,
    "bias": -1.790909090909,
    "cohens_d": 2.023826009354,
    "enrichment": 2.0,
    "f1": 0.769230769231,
    "fn": 1.0,
    "fp": 2.0,
    "fpr": 0.166666666667,
    "hit_rate": 1.0,
    "kendall": 0.717108788292,
    "mcc": 0.507092552837,
    "mean_difference": 0.408333333333,
    "npv": 1.0,
    "pearson": 0.926611022474,
    "precision": 0.714285714286,
    "r2": -2.660414022843,
    "recall": 0.833333333333,
    "rmse": 1.952969766558,
    "spearman": 0.845997130571,
    "specificity": 0.833333333333,
    "tn": 4.0,
    "tp": 5.0,
    "within_tolerance": 0.090909090909,
}


def test_every_benchmark_statistic_matches_the_benchmark_backend():
    m = tm.metrics
    p, t, s = PARITY_PREDICTIONS, PARITY_TRUTHS, PARITY_SCORES
    labels, called = PARITY_LABELS, PARITY_CALLED
    cut = m.labels_at(s, 0.5, "y", "n")
    ours = {
        "abs_error": m.mae(p, t),
        "within_tolerance": m.within_tolerance(p, t, 0.5),
        "accuracy": m.accuracy(called, labels),
        "hit_rate": m.hit_rate(s, labels, "y", 0.25),
        "enrichment": m.enrichment(s, labels, "y", 0.25),
        **{k: getattr(m, k)(p, t) for k in ("pearson", "spearman", "kendall", "rmse", "bias", "r2")},
        **{k: getattr(m, k)(called, labels, "y") for k in ("f1", "precision", "recall", "mcc")},
        **{k: getattr(m, k)(s, labels, "y") for k in ("auroc", "auprc", "mean_difference", "cohens_d")},
        **{k: float(v) for k, v in m.confusion(called, labels, "y").items()},
        **{k: getattr(m, k)(cut, labels, "y") for k in ("specificity", "fpr", "npv", "balanced_accuracy")},
    }
    assert ours == pytest.approx(BENCHMARK, abs=1e-9)


def test_bootstrap_interval_is_repeatable_and_drops_undefined_resamples():
    first = tm.metrics.bootstrap_ci(tm.metrics.spearman, PREDICTIONS, TRUTHS, n=200, seed=1)
    assert first == tm.metrics.bootstrap_ci(tm.metrics.spearman, PREDICTIONS, TRUTHS, n=200, seed=1)
    assert first["value"] == tm.metrics.spearman(PREDICTIONS, TRUTHS)
    assert first["low"] <= first["high"]
    # three rows: a resample drawing one row three times (1 in 9) has no spearman, the rest give 1
    ranked = tm.metrics.bootstrap_ci(tm.metrics.spearman, [1, 2, 3], [1, 2, 3], n=200, seed=1)
    assert (ranked["low"], ranked["high"]) == (1.0, 1.0) and 150 < ranked["resamples"] < 200
    exact = tm.metrics.bootstrap_ci(tm.metrics.mae, TRUTHS, TRUTHS, n=50)
    assert (exact["low"], exact["high"], exact["resamples"]) == (0.0, 0.0, 50)


def test_bootstrap_percentiles_interpolate_between_resamples():
    calls = iter(range(100))

    def counter(predictions, truths):  # the resamples score 0, 1, 2, 3, 4
        return next(calls)

    got = tm.metrics.bootstrap_ci(counter, [1, 2], [1, 2], n=5, level=0.95)
    assert (got["low"], got["high"]) == (pytest.approx(0.1), pytest.approx(3.9))


def test_paired_bootstrap_ties_a_model_with_itself_and_separates_a_better_one():
    same = tm.metrics.paired_bootstrap(tm.metrics.mae, PREDICTIONS, PREDICTIONS, TRUTHS, n=100)
    assert (same["difference"], same["low"], same["high"], same["tied"]) == (0.0, 0.0, 0.0, True)
    truths = [float(i) for i in range(30)]
    close, far = [v + 0.1 for v in truths], [v + 3.0 for v in truths]
    apart = tm.metrics.paired_bootstrap(tm.metrics.mae, far, close, truths, n=200)
    assert apart["difference"] == pytest.approx(2.9) and apart["tied"] is False


def test_paired_bootstrap_compares_only_rows_both_models_scored():
    # scored separately, a's missing row would leave a on row 0 alone and b on both: -3.5
    for gap in (float("nan"), float("inf"), None):
        got = tm.metrics.paired_bootstrap(tm.metrics.mae, [2, gap], [1, 110], [0, 100], n=20)
        assert (got["difference"], got["low"], got["high"], got["tied"]) == (1.0, 1.0, 1.0, False)


def test_paired_bootstrap_with_no_row_both_models_scored_is_undefined():
    undefined = {"difference": None, "low": None, "high": None, "tied": None, "resamples": 0}
    for gap in (float("nan"), float("inf"), None):
        assert tm.metrics.paired_bootstrap(tm.metrics.mae, [gap] * 3, [1, 2, 3], [1, 2, 4], n=5) == undefined
        assert tm.metrics.paired_bootstrap(tm.metrics.mae, [1, 2, 3], [gap] * 3, [1, 2, 4], n=5) == undefined
    assert tm.metrics.paired_bootstrap(tm.metrics.mae, [], [], [], n=5) == undefined


def test_abs_errors_leave_out_rows_the_other_metrics_leave_out():
    gap = float("nan")
    got = tm.metrics.abs_errors([1, None, gap, float("inf"), 4], [2, 2, 2, 2, 2])
    assert got == [1.0, 2.0]
    assert sum(got) / len(got) == tm.metrics.mae([1, None, gap, float("inf"), 4], [2, 2, 2, 2, 2])


def test_per_group_weighs_groups_equally_and_counts_the_undefined():
    got = tm.metrics.per_group(
        tm.metrics.spearman,
        [1, 2, 3, 1, 3, 2, 1, 2, 9],
        [1, 2, 3, 1, 2, 3, 5, 5, 5],
        ["a", "a", "a", "b", "b", "b", "c", "c", "c"],
    )
    assert got["groups"] == {"a": pytest.approx(1.0), "b": pytest.approx(0.5), "c": None}
    assert got["value"] == pytest.approx(0.75) and got["skipped"] == 1


# ---- splits ----------------------------------------------------------------------------------------


def covers_each_row_once(parts, count):
    return sorted(i for part in parts for i in part) == list(range(count))


def test_group_split_keeps_groups_whole_and_repeats_with_a_seed():
    labels = [i // 7 for i in range(70)]
    parts = tm.splits.group(labels, 0.2, seed=3)
    assert covers_each_row_once(parts, 70)
    assert not {labels[i] for i in parts[0]} & {labels[i] for i in parts[1]}
    assert parts == tm.splits.group(labels, 0.2, seed=3)
    assert parts != tm.splits.group(labels, 0.2, seed=4)


def test_small_groups_are_shared_between_validation_and_test():
    # offered to validation first, the three single rows would all go there and leave test empty
    train, val, test = tm.splits.group([0, 1, 2] + [3] * 6, (0.3, 0.3), seed=0)
    assert train == [3, 4, 5, 6, 7, 8] and len(val) + len(test) == 3 and val and test


def test_rounding_up_both_held_parts_still_leaves_a_group_to_train_on():
    train, val, test = tm.splits.group(range(4), (0.4, 0.4), seed=0)  # each part rounds up to 2 rows
    assert covers_each_row_once((train, val, test), 4) and train and val and test


def test_a_test_set_is_a_third_part_and_bad_fractions_are_refused():
    train, val, test = tm.splits.random_split(100, (0.2, 0.1), seed=0)
    assert covers_each_row_once((train, val, test), 100)
    assert (len(val), len(test)) == (20, 10)
    for fractions in (0, 1.2, (0.6, 0.5)):
        with pytest.raises(ValueError, match="held-out fractions"):
            tm.splits.random_split(10, fractions)


def test_stratified_keeps_each_class_share():
    labels = ["a"] * 50 + ["b"] * 10
    train, val = tm.splits.stratified(labels, 0.2, seed=0)
    assert covers_each_row_once((train, val), 60)
    assert sum(labels[i] == "b" for i in val) == 2 and sum(labels[i] == "a" for i in val) == 10


def test_by_time_holds_out_the_newest_without_splitting_a_time():
    # a quarter of 8 rows cuts between the two April rows, so both stay in training
    times = ["2024-01", "2024-02", "2024-02", "2024-03", "2024-03", "2024-04", "2024-04", "2024-05"]
    train, val = tm.splits.by_time(list(reversed(times)), 0.25)
    assert val == [0]
    assert covers_each_row_once((train, val), len(times))


def test_by_time_moves_a_cut_back_when_moving_it_on_would_empty_a_part():
    # a tie at rows 5 to 7 sits on the first cut (6): forward meets the second cut (8), back does not
    assert tm.splits.by_time([0, 1, 2, 3, 4, 5, 5, 5, 8, 9], (0.2, 0.2)) == (
        [0, 1, 2, 3, 4], [5, 6, 7], [8, 9]
    )
    # the nearest change for the first cut (9) is the last one, which the test set needs
    times = ["A"] * 5 + ["B"] * 4 + ["C"]
    assert tm.splits.by_time(times, (0.1, 0.1)) == ([0, 1, 2, 3, 4], [5, 6, 7, 8], [9])


def test_mutation_count_split():
    variants = ["ACDE", "KCDE", "ACDK", "KKDE"]
    train, val = tm.splits.by_mutations(variants, "ACDE", train_max=1)
    assert train == [0, 1, 2] and val == [3]


def test_position_split_holds_out_every_variant_touching_a_held_position():
    parent = "ACDEFGHIKL"

    def mutate(*positions):
        return "".join("W" if at in positions else letter for at, letter in enumerate(parent, 1))

    # every single variant, and doubles at each pair of neighbours, so some touch one held position only
    variants = [mutate(p) for p in range(1, 11)] + [mutate(p, p + 1) for p in range(1, 10)]
    train, val = tm.splits.by_position(variants, parent, fraction=0.2, seed=0)
    held = {i + 1 for i in val if i < 10}  # the single variants say which positions were held out
    assert len(held) == 2 and covers_each_row_once((train, val), 19)
    for i, variant in enumerate(variants):
        sites = {int(m[1:-1]) for m in tm.metrics.mutations(variant, parent)}
        assert (i in val) == bool(sites & held)


def test_folds_cover_every_row_once():
    held = [i for which in range(5) for i in tm.splits.fold(53, k=5, which=which)[1]]
    assert sorted(held) == list(range(53))


def test_one_fold_is_refused_rather_than_holding_out_everything():
    with pytest.raises(ValueError, match="at least 2"):
        tm.splits.fold(4, k=1)


def test_folds_keep_groups_whole():
    groups = [i // 4 for i in range(40)]
    for which in range(5):
        train, val = tm.splits.fold(groups, k=5, which=which)
        assert not {groups[i] for i in train} & {groups[i] for i in val}


def test_a_validation_pair_shares_neither_side_with_training():
    left = [i % 20 for i in range(400)]
    right = [(i // 20) % 20 for i in range(400)]
    train, val = tm.splits.by_interaction(left, right, 0.25)
    assert val
    assert not {left[i] for i in train} & {left[i] for i in val}
    assert not {right[i] for i in train} & {right[i] for i in val}


def test_an_interaction_split_keeps_a_group_of_each_side_for_training():
    # all four pairs are linked; holding both left groups would leave nothing to train on
    left, right = [2, 0, 0, 0], [2, 1, 2, 1]
    for seed in range(10):
        train, val = tm.splits.by_interaction(left, right, 0.2, seed=seed)
        assert train and val
        assert not {left[i] for i in train} & {left[i] for i in val}
        assert not {right[i] for i in train} & {right[i] for i in val}


# Stands in for MMseqs2 `easy-cluster`: sequences sharing their first three residues are one cluster,
# headed by its first member, and the arguments are kept to check what was asked.
FAKE_MMSEQS = """#!{python}
import sys
from pathlib import Path

Path(sys.argv[0]).with_name("args.txt").write_text(" ".join(sys.argv[1:]))
words = Path(sys.argv[2]).read_text().split()
heads, rows = {{}}, []
for name, sequence in zip(words[0::2], words[1::2]):
    rows.append(heads.setdefault(sequence[:3], name[1:]) + "\\t" + name[1:])
Path(sys.argv[3] + "_cluster.tsv").write_text("\\n".join(rows) + "\\n")
"""


@pytest.fixture
def mmseqs(tmp_path, monkeypatch):
    if sys.platform == "win32":
        pytest.skip("the stand-in binary is a script with a shebang")
    binary = tmp_path / "mmseqs"
    binary.write_text(FAKE_MMSEQS.format(python=sys.executable))
    binary.chmod(0o755)
    monkeypatch.setenv("TAMARIND_MMSEQS", str(binary))
    return tmp_path / "args.txt"


def test_identity_split_keeps_each_cluster_on_one_side(mmseqs):
    families = ["ACD", "EFG", "HIK", "LMN", "PQR"]
    sequences = [f + "W" * (i % 3) for f in families for i in range(4)]
    clusters = tm.splits.cluster_by_identity(sequences, threshold=0.4)
    assert len(set(clusters)) == 5
    assert "--min-seq-id 0.4" in mmseqs.read_text()
    train, val = tm.splits.by_identity(sequences, threshold=0.4, fractions=0.2)
    assert covers_each_row_once((train, val), 20)
    assert not {sequences[i][:3] for i in train} & {sequences[i][:3] for i in val}


def test_near_leakage_finds_held_out_rows_in_a_training_cluster(mmseqs):
    found = tm.checks.near_leakage(["ACDEF", "KLMNP"], ["ACDWW", "RSTVY"], threshold=0.9)
    assert found and found[0]["count"] == 1 and found[0]["severity"] == "error"


def test_identity_split_without_mmseqs_says_so(monkeypatch, tmp_path):
    monkeypatch.delenv("TAMARIND_MMSEQS", raising=False)
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(RuntimeError, match="needs MMseqs2"):
        tm.splits.by_identity(["ACDE", "KLMN"])


# ---- checks ----------------------------------------------------------------------------------------


def test_leakage_and_duplicates_are_reported():
    findings = tm.checks.leakage(["ACDE", "KKKK"], ["ACDE"])
    assert findings and findings[0]["count"] == 1
    assert tm.checks.duplicates(["A", "A", "B"], [1.0, 2.0, 3.0])


def test_missing_labels_do_not_count_as_conflicting_labels():
    found = tm.checks.duplicates(
        ["ACDE", "ACDE", "GHIK", "GHIK", "KLMN", "KLMN"],
        ["a", None, "b", float("nan"), "a", "b"],
    )
    assert {f["check"]: f["count"] for f in found} == {"duplicates": 3, "conflicting_labels": 1}


def test_sequence_and_label_checks():
    found = {f["check"]: f["count"] for f in tm.checks.sequences(["ACDX", "", "ACDEFG"], max_length=5)}
    assert found == {"non_canonical": 1, "empty": 1, "too_long": 1}
    assert tm.checks.labels([1, 1, 1])[0]["check"] == "constant_label"
    rare = tm.checks.labels(["a"] * 99 + ["b"])
    assert [f["check"] for f in rare] == ["rare_class"]
    assert tm.checks.labels([1.0, None, 2.0])[0]["check"] == "missing_labels"
    assert tm.checks.labels(iter([1.0, None, 2.0]))[0]["count"] == 1  # read once, not twice


def test_pandas_nullable_columns_read_their_missing_cells_as_missing():
    pd = pytest.importorskip("pandas")
    train = pd.Series(["ACDE", None, "KLMN"], dtype="string")  # the missing cell is pd.NA
    found = tm.checks.split(train, pd.Series(["PQRS", None], dtype="string"))
    assert [(f["check"], f["count"]) for f in found if f["check"] == "empty"] == [("empty", 2)]
    assert tm.checks.labels(pd.Series([1, None, 2], dtype="Int64"))[0]["check"] == "missing_labels"
    assert tm.metrics.mae(pd.Series([1.0, None, 3.0], dtype="Float64"), [2, 5, 3]) == pytest.approx(0.5)
    assert tm.metrics.accuracy(pd.Series(["y", None], dtype="string"), ["y", "n"]) == pytest.approx(1.0)


def test_a_tag_on_one_side_of_a_split_is_a_construct_artifact():
    train = ["ACDEFG"] * 9 + ["ACDEFGHHHHHH"]
    held = ["ACDEFGHHHHHH"] * 5 + ["ACDEFG"] * 5
    found = tm.checks.construct_artifacts(train, held)
    assert len(found) == 1 and "His" in found[0]["message"]


def test_a_lowercase_tag_is_found_as_an_uppercase_one_is():
    train = ["ACDEFG"] * 9 + ["ACDEFGHHHHHH"]
    held = ["ACDEFGHHHHHH"] * 5 + ["ACDEFG"] * 5
    lower = tm.checks.construct_artifacts([s.lower() for s in train], [s.lower() for s in held])
    assert lower == tm.checks.construct_artifacts(train, held) and len(lower) == 1


def test_a_missing_sequence_is_reported_not_raised():
    nan = float("nan")  # one object on both sides, as numpy's nan is
    found = tm.checks.split(["ACDE", None, "KLMN", nan], ["PQRS", None, nan])
    assert [(f["check"], f["count"]) for f in found if f["check"] == "empty"] == [("empty", 4)]
    assert "leakage" not in {f["check"] for f in found}  # two blanks are not a shared row


def test_split_runs_every_check_prints_and_never_raises(capsys):
    found = tm.checks.split(["ACDE", "ACDE", "KLMN"], ["ACDE", "PQRS"], train_labels=[1.0, 2.0, 3.0])
    assert {f["check"] for f in found} >= {"duplicates", "conflicting_labels", "leakage"}
    assert "[tamarind] error: 1 of 2 held-out rows are in the training set" in capsys.readouterr().out


def test_split_checks_both_conflicting_and_missing_labels_from_an_iterator():
    found = tm.checks.split(["ACDE", "ACDE", "KLMN"], ["PQRS"], train_labels=iter([1.0, 2.0, None]))
    assert {f["check"]: f["count"] for f in found} == {"duplicates": 1, "conflicting_labels": 1, "missing_labels": 1}
