"""Utility metrics for all three target types (protocol §7.3, S52, S56-S58).

The metric helpers are checked against values computed by hand below, and the
end-to-end path is checked on tiny hand-made tables: class alignment to the
card's class order, the missing-class flag, and the single-class flag.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from assoc.utility import (
    _fit_predict_proba,
    brier_binary,
    brier_multiclass,
    ece,
    legal_classes,
    macro_ovr_auroc,
    rmse,
    score_utility,
)
from tests.conftest import base_card, card_from, write_csv


# ------------------------------------------------------------------ ECE
def test_ece_two_bins_by_hand():
    # 15 equal-width bins of width 1/15. 0.10 and 0.12 fall in bin 1 ([1/15, 2/15));
    # 0.90 and 0.95 fall in bin 13 ([13/15, 14/15)).
    confidence = [0.10, 0.12, 0.90, 0.95]
    correct = [0.0, 0.0, 1.0, 1.0]
    # bin 1:  share 0.5, |mean conf 0.11 - accuracy 0.0| = 0.11
    # bin 13: share 0.5, |mean conf 0.925 - accuracy 1.0| = 0.075
    expected = 0.5 * 0.11 + 0.5 * 0.075
    assert ece(confidence, correct) == pytest.approx(expected)


def test_ece_is_zero_for_a_perfectly_calibrated_bin():
    confidence = [0.5, 0.5, 0.5, 0.5]
    correct = [1.0, 1.0, 0.0, 0.0]
    assert ece(confidence, correct) == pytest.approx(0.0)


def test_ece_counts_confidence_one():
    assert ece([1.0, 1.0], [1.0, 0.0]) == pytest.approx(0.5)


def test_ece_of_nothing_is_nan():
    assert np.isnan(ece([], []))


# ---------------------------------------------------------------- Brier
def test_brier_binary_by_hand():
    # (0.8-1)^2 + (0.3-0)^2 + (0.6-1)^2 = 0.04 + 0.09 + 0.16 = 0.29; / 3
    assert brier_binary([0.8, 0.3, 0.6], [1, 0, 1]) == pytest.approx(0.29 / 3)


def test_brier_multiclass_by_hand():
    proba = [[0.7, 0.2, 0.1], [0.1, 0.1, 0.8]]
    y = [0, 2]
    # row 0: 0.09 + 0.04 + 0.01 = 0.14 ; row 1: 0.01 + 0.01 + 0.04 = 0.06
    assert brier_multiclass(proba, y, 3) == pytest.approx((0.14 + 0.06) / 2)


def test_brier_multiclass_of_a_perfect_prediction_is_zero():
    assert brier_multiclass([[1.0, 0.0], [0.0, 1.0]], [0, 1], 2) == pytest.approx(0.0)


# ------------------------------------------------- macro one-vs-rest AUROC
def test_macro_ovr_auroc_by_hand():
    y = [0, 0, 1, 1, 2, 2]
    proba = np.array(
        [
            [0.9, 0.05, 0.05],
            [0.7, 0.2, 0.1],
            [0.2, 0.7, 0.1],
            [0.3, 0.6, 0.1],
            [0.1, 0.2, 0.7],
            [0.2, 0.3, 0.5],
        ]
    )
    # Each class's score separates its two rows from the other four perfectly,
    # so every one-vs-rest AUROC is 1.0 and the macro average is 1.0.
    macro, skipped = macro_ovr_auroc(y, proba, 3)
    assert macro == pytest.approx(1.0)
    assert skipped == []


def test_macro_ovr_auroc_skips_a_class_absent_from_the_test_labels():
    y = [0, 0, 1, 1]
    proba = np.array([[0.9, 0.1, 0.0], [0.6, 0.4, 0.0], [0.4, 0.6, 0.0], [0.1, 0.9, 0.0]])
    macro, skipped = macro_ovr_auroc(y, proba, 3)
    assert skipped == [2]
    assert macro == pytest.approx(1.0)       # the average of classes 0 and 1 only


def test_macro_ovr_auroc_of_one_imperfect_class():
    # class 0: scores 0.6, 0.4 for its rows against 0.5, 0.5 -> 2 ties + ...
    y = [0, 1]
    proba = np.array([[0.6, 0.4], [0.4, 0.6]])
    macro, skipped = macro_ovr_auroc(y, proba, 2)
    assert macro == pytest.approx(1.0)
    assert skipped == []


# ------------------------------------------------------------------ RMSE
def test_rmse_by_hand():
    # errors 1, -1, 2 -> mean square (1 + 1 + 4) / 3 = 2 -> sqrt(2)
    assert rmse([1.0, 2.0, 3.0], [2.0, 1.0, 5.0]) == pytest.approx(np.sqrt(2.0))


# ------------------------------------------------------- end to end, binary
BINARY_COLUMNS = ["x1", "x2", "cat", "label"]


def _binary_tables():
    """Two numeric features that separate the two classes with a wide margin.

    24 training rows: XGBoost's defaults need more than a handful of rows
    before any split is accepted, and a model that cannot split predicts a
    constant, whose AUROC is 0.5 whatever the data looks like.
    """
    rows_train = []
    for i in range(12):
        rows_train.append([0.00 + 0.05 * i, 0.10 + 0.05 * i, "p" if i % 2 else "q", "no"])
        rows_train.append([2.00 + 0.05 * i, 2.10 + 0.05 * i, "q" if i % 2 else "p", "yes"])
    rows_test = [
        [0.3, 0.4, "p", "no"], [0.4, 0.3, "q", "no"],
        [2.3, 2.4, "q", "yes"], [2.4, 2.3, "p", "yes"],
    ]
    return (
        BINARY_COLUMNS,
        pd.DataFrame(rows_train, columns=BINARY_COLUMNS),
        pd.DataFrame(rows_test, columns=BINARY_COLUMNS),
    )


def test_binary_utility_is_perfect_on_separable_tables(tmp_path):
    columns, train, test = _binary_tables()
    csv = write_csv(tmp_path / "t.csv", columns, train.values.tolist())
    card = card_from(tmp_path, base_card(csv, columns, ["x1", "x2"]))

    out = score_utility(card, train, test)
    assert out["metric"] == "auroc"
    assert out["classes"][0] == "yes"                     # the positive class comes first
    assert out["primary"] == pytest.approx(1.0)
    for name, entry in out["models"].items():
        assert entry["auroc"] == pytest.approx(1.0), name
    assert "ece" in out["models"]["logistic_regression"]
    assert "brier" in out["models"]["xgboost"]
    assert "ece" not in out["models"]["gaussian_nb"]      # only LR and XGBoost (S52)
    assert out["rows"] == {
        "train_used": 24, "train_dropped_bad_label": 0,
        "test_used": 4, "test_dropped_bad_label": 0,
    }
    assert out["flags"] == []


def test_binary_utility_drops_rows_with_an_illegal_label(tmp_path):
    columns, train, test = _binary_tables()
    csv = write_csv(tmp_path / "t.csv", columns, train.values.tolist())
    card = card_from(tmp_path, base_card(csv, columns, ["x1", "x2"]))
    invented = pd.concat(
        [train, pd.DataFrame([[1.0, 1.0, "p", "maybe"]], columns=columns)], ignore_index=True
    )
    out = score_utility(card, invented, test)
    assert out["rows"]["train_used"] == 24
    assert out["rows"]["train_dropped_bad_label"] == 1
    assert out["primary"] == pytest.approx(1.0)


def test_binary_utility_flags_a_single_class_table(tmp_path):
    columns, train, test = _binary_tables()
    csv = write_csv(tmp_path / "t.csv", columns, train.values.tolist())
    card = card_from(tmp_path, base_card(csv, columns, ["x1", "x2"]))
    one_class = train[train["label"] == "yes"].reset_index(drop=True)

    out = score_utility(card, one_class, test)
    assert any("single class" in flag for flag in out["flags"]) or any(
        "missing" in flag for flag in out["flags"]
    )
    assert np.isnan(out["primary"])
    for entry in out["models"].values():
        assert np.isnan(entry["auroc"])
        assert "single class" in entry["flag"]


# --------------------------------------------------- end to end, multiclass
MULTI_COLUMNS = ["x", "cat", "label"]
# Four rows per class, each class marked by its own category. A class the
# training table does not contain therefore has no category of its own either,
# so its one-hot block is all zeros at test time (handle_unknown="ignore").
MULTI_ROWS = [
    [float(i), cat, label]
    for i in range(4)
    for cat, label in (("p", "A"), ("q", "B"), ("r", "C"))
]


def _multiclass_card(tmp_path):
    csv = write_csv(tmp_path / "m.csv", MULTI_COLUMNS, MULTI_ROWS)
    card = base_card(csv, MULTI_COLUMNS, ["x"])
    card["target_type"] = "multiclass"
    card.pop("positive_class")
    card["target_classes"] = {"A": "A", "B": "B", "C": "C"}      # the class order
    return card_from(tmp_path, card, name="multi")


def test_multiclass_class_order_comes_from_the_card(tmp_path):
    card = _multiclass_card(tmp_path)
    test = pd.DataFrame(MULTI_ROWS, columns=MULTI_COLUMNS)
    assert legal_classes(card, test) == ["A", "B", "C"]


class _StubClassifier:
    """Returns fixed probabilities, so the alignment can be checked by hand."""

    def __init__(self, proba):
        self.proba = np.asarray(proba, dtype=float)
        self.fitted_labels = None

    def fit(self, x, y):
        self.fitted_labels = sorted(set(int(v) for v in y))
        return self

    def predict_proba(self, x):
        return self.proba


def test_probabilities_are_aligned_to_the_card_class_list():
    """A class missing from the training table gets probability 0 (S56)."""
    x_train = np.zeros((4, 2))
    y_train = np.array([0, 0, 2, 2])          # class 1 is absent
    x_test = np.zeros((3, 2))
    # The stub was fitted on two labels, so it returns two columns: the first
    # for class 0, the second for class 2.
    stub = _StubClassifier([[0.8, 0.2], [0.3, 0.7], [0.5, 0.5]])
    proba = _fit_predict_proba(stub, x_train, y_train, x_test, 3)

    assert stub.fitted_labels == [0, 1]       # remapped to 0...m-1 before fitting
    assert proba.shape == (3, 3)
    assert proba[:, 0].tolist() == [0.8, 0.3, 0.5]
    assert proba[:, 1].tolist() == [0.0, 0.0, 0.0]     # the missing class
    assert proba[:, 2].tolist() == [0.2, 0.7, 0.5]


def test_multiclass_utility_aligns_classes_and_flags_a_missing_one(tmp_path):
    card = _multiclass_card(tmp_path)
    # The training table has no "C" row at all: S56 says C's probability is 0
    # everywhere, and the table is flagged.
    train = pd.DataFrame([r for r in MULTI_ROWS if r[2] != "C"], columns=MULTI_COLUMNS)
    test = pd.DataFrame(MULTI_ROWS, columns=MULTI_COLUMNS)
    out = score_utility(card, train, test)

    assert out["metric"] == "macro_ovr_auroc"
    assert out["classes"] == ["A", "B", "C"]
    assert out["train_class_counts"] == {"A": 4, "B": 4, "C": 0}
    assert any("classes missing from the training table: ['C']" == flag for flag in out["flags"])
    # C's score is the constant 0, so its one-vs-rest AUROC is 0.5; A and B are
    # each marked by their own category, so a linear model separates them
    # perfectly: macro = (1 + 1 + 0.5) / 3.
    assert out["models"]["logistic_regression"]["auroc"] == pytest.approx(2.5 / 3)
    for name, entry in out["models"].items():
        # The tree models send the unseen category into one of the two pure
        # leaves, which costs that class some ranking, so only a lower bound is
        # predictable for them.
        assert 0.5 <= entry["auroc"] <= 1.0, name
    assert "ece" in out["models"]["logistic_regression"]
    assert "brier" in out["models"]["logistic_regression"]
    assert np.isfinite(out["primary"])


def test_multiclass_utility_flags_a_class_absent_from_the_test_split(tmp_path):
    card = _multiclass_card(tmp_path)
    train = pd.DataFrame(MULTI_ROWS, columns=MULTI_COLUMNS)
    test = pd.DataFrame([r for r in MULTI_ROWS if r[2] != "C"], columns=MULTI_COLUMNS)
    out = score_utility(card, train, test)
    for name, entry in out["models"].items():
        assert entry["classes_absent_from_test"] == ["C"], name


# --------------------------------------------------- end to end, regression
def test_regression_utility_on_an_exact_linear_table(tmp_path):
    columns = ["x", "cat", "y"]
    rows = [[float(i), "p" if i % 2 else "q", 2.0 * i + 1.0] for i in range(12)]
    csv = write_csv(tmp_path / "r.csv", columns, rows)
    card = base_card(csv, columns, ["x", "y"])
    card["target_type"] = "regression"
    card.pop("positive_class")
    card = card_from(tmp_path, card, name="reg")

    train = pd.DataFrame(rows, columns=columns)
    test = pd.DataFrame([[float(i) + 0.5, "p", 2.0 * (i + 0.5) + 1.0] for i in range(11)],
                        columns=columns)
    out = score_utility(card, train, test)

    assert out["metric"] == "r2"
    assert set(out["models"]) == {
        "linear_regression", "decision_tree", "random_forest", "xgboost", "catboost"
    }
    # y = 2x + 1 exactly, so linear regression is exact.
    assert out["models"]["linear_regression"]["r2"] == pytest.approx(1.0, abs=1e-9)
    assert out["models"]["linear_regression"]["rmse"] == pytest.approx(0.0, abs=1e-9)
    assert out["primary"] == pytest.approx(
        float(np.mean([m["r2"] for m in out["models"].values()]))
    )
    assert out["flags"] == []
