"""The transaction view: protocol §4.1, S13, S14 and the %g rule."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from assoc.itemize import Itemizer, categorical_value, item_column, top_value_share


def numeric_frame(values, name="x"):
    return pd.DataFrame({name: values})


# -- parsing ---------------------------------------------------------------
@pytest.mark.parametrize(
    "item, column",
    [
        ("x=<26", "x"),
        ("y=[41,49.2)", "y"),
        ("t=<=50K", "t"),             # the value itself contains '='
        ("u=>=50", "u"),
        ("v=NA", "v"),
    ],
)
def test_item_column_is_the_text_before_the_first_equals(item, column):
    assert item_column(item) == column


# -- the %g rule -----------------------------------------------------------
def test_numbers_in_categorical_columns_use_g_format():
    df = pd.DataFrame({"c": ["2.0", "2", " 2 ", "3.50", "x", "<=50K"]})
    itz = Itemizer(numeric_cols=[]).fit(df)
    items = itz.item_frame(df)["c"].tolist()
    assert items[:3] == ["c=2", "c=2", "c=2"]       # 2.0 and 2 give the same item
    assert items[3] == "c=3.5"
    assert items[4:] == ["c=x", "c=<=50K"]


def test_categorical_value_leaves_text_alone():
    assert categorical_value(" Self-emp-inc ") == "Self-emp-inc"
    assert categorical_value("<=50K") == "<=50K"
    assert categorical_value(2.0) == "2"
    assert categorical_value(2) == "2"


# -- S14 -------------------------------------------------------------------
def test_s14_drops_a_column_at_995_percent_and_keeps_one_at_98():
    n = 1000
    df = pd.DataFrame(
        {
            "flat": ["a"] * 995 + ["b"] * 5,          # 99.5% -> left out
            "almost": ["a"] * 980 + ["b"] * 20,       # 98.0% -> kept
            "spread": ["a"] * 500 + ["b"] * 500,
        }
    )
    assert len(df) == n
    itz = Itemizer(numeric_cols=[]).fit(df)
    assert "flat" not in itz.cols
    assert "almost" in itz.cols and "spread" in itz.cols
    assert itz.near_constant == pytest.approx({"flat": 0.995})
    assert "flat" not in itz.item_frame(df).columns
    assert itz.to_spec()["near_constant_excluded"] == pytest.approx({"flat": 0.995})


def test_s14_applies_to_numeric_columns_too():
    df = pd.DataFrame({"num": [0.0] * 995 + [1.0, 2.0, 3.0, 4.0, 5.0]})
    itz = Itemizer(numeric_cols=["num"]).fit(df)
    assert itz.cols == []
    assert set(itz.near_constant) == {"num"}


def test_transaction_exclude_comes_before_s14():
    df = pd.DataFrame({"keep": ["a", "b"], "drop": ["a", "a"]})
    itz = Itemizer(numeric_cols=[], exclude=["drop"]).fit(df)
    assert itz.cols == ["keep"]
    assert itz.near_constant == {}         # an excluded column is not reported by S14


def test_top_value_share():
    assert top_value_share(pd.Series(["a", "a", "b"])) == pytest.approx(2 / 3)
    assert top_value_share(pd.Series([], dtype=object)) == 0.0


# -- numeric bins ----------------------------------------------------------
def test_point_mass_gets_its_own_item_and_four_bins():
    # 40% zeros -> own item; the rest in 4 bins.
    values = [0] * 40 + list(range(1, 61))
    itz = Itemizer(numeric_cols=["x"]).fit(numeric_frame(values))
    spec = itz.spec["x"]
    assert spec["mode"] == 0
    assert len(spec["labels"]) == 4
    labels = itz.item_frame(numeric_frame([0, 1, 60]))["x"].tolist()
    assert labels[0] == "x=0"
    assert labels[1].startswith("x=<")
    assert labels[2].startswith("x=>=")


def test_five_bins_without_a_point_mass():
    itz = Itemizer(numeric_cols=["x"]).fit(numeric_frame(list(range(100))))
    assert len(itz.spec["x"]["labels"]) == 5
    assert len(itz.spec["x"]["inner"]) == 4


def test_too_few_values_give_a_single_bin():
    itz = Itemizer(numeric_cols=["x"]).fit(numeric_frame([1, 2, 3]))
    assert itz.spec["x"]["labels"] == ["x=any"]
    assert itz.item_frame(numeric_frame([99]))["x"].tolist() == ["x=any"]


def test_frozen_bins_and_unseen_values():
    train = numeric_frame(list(range(100)))
    itz = Itemizer(numeric_cols=["x"]).fit(train)
    vocab = itz.vocab(train)
    frozen = list(itz.spec["x"]["inner"])

    # Out-of-range values fall in the end bins; the bins themselves never move.
    labels = itz.item_frame(numeric_frame([-500, 500]))["x"].tolist()
    assert labels[0] == itz.spec["x"]["labels"][0]
    assert labels[1] == itz.spec["x"]["labels"][-1]
    assert list(itz.spec["x"]["inner"]) == frozen

    # A value the training rows never showed is counted and dropped (S13).
    df = pd.DataFrame({"x": [1, 2], "c": ["a", "zzz"]})
    itz2 = Itemizer(numeric_cols=["x"]).fit(pd.DataFrame({"x": list(range(100)), "c": ["a"] * 50 + ["b"] * 50}))
    vocab2 = itz2.vocab(pd.DataFrame({"x": list(range(100)), "c": ["a"] * 50 + ["b"] * 50}))
    oh = itz2.onehot(df, vocab2)
    assert oh.attrs["oov_items"] == ["c=zzz"]
    assert list(oh.columns) == list(vocab2)
    assert not oh["c=b"].any()


def test_missing_and_non_numeric_values_become_na_items():
    itz = Itemizer(numeric_cols=["x"]).fit(numeric_frame(list(range(100))))
    labels = itz.item_frame(pd.DataFrame({"x": [np.nan, "oops"]}))["x"].tolist()
    assert labels == ["x=NA", "x=NA"]


def test_numbers_in_labels_use_g_format():
    values = [0.0] * 30 + list(np.linspace(1.0, 49.2, 70))
    itz = Itemizer(numeric_cols=["x"]).fit(numeric_frame(values))
    for label in itz.spec["x"]["labels"]:
        assert "0000" not in label                 # %g, not full float precision


def test_spec_round_trip():
    train = pd.DataFrame({"x": list(range(100)), "c": ["a"] * 60 + ["b"] * 40})
    itz = Itemizer(numeric_cols=["x"]).fit(train)
    back = Itemizer.from_spec(itz.to_spec())
    assert back.cols == itz.cols
    pd.testing.assert_frame_equal(back.item_frame(train), itz.item_frame(train))
