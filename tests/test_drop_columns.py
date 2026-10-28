"""A card's ``drop_columns`` leave every table, not just the cleaned data (status.md §2.27).

The card declares and types every source column, dropped ones included (S15), but
from data preparation on the tables never have a dropped column. Before
2026-10-28 ``Card.columns`` and the type lists still carried it, so the sampler
rejected every generated row as missing it and the utility design matrix asked
for it; the bank smoke found both (0 valid rows of 2,000).
"""
from __future__ import annotations

import pandas as pd

from assoc.sample import parse_text
from assoc.utility import score_utility
from tests.conftest import base_card, card_from, write_csv

COLUMNS = ["age", "leak", "colour", "label"]


def _card(tmp_path):
    rows = [[20 + i, i, "red" if i % 2 else "blue", "yes" if i % 3 else "no"] for i in range(30)]
    csv = write_csv(tmp_path / "d.csv", COLUMNS, rows)
    raw = base_card(csv, COLUMNS, ["age", "leak"], drop_columns=["leak"])
    return card_from(tmp_path, raw)


def test_every_column_list_leaves_the_dropped_column_out(tmp_path):
    card = _card(tmp_path)
    assert card.columns == ["age", "colour", "label"]
    assert card.source_columns == COLUMNS
    assert card.numeric == ["age"] and "leak" not in card.categorical
    assert "leak" not in card.transaction_columns
    assert card.start_column == "age" and card.target == "label"


def test_a_generated_row_without_the_dropped_column_is_valid(tmp_path):
    card = _card(tmp_path)
    record, order, reason = parse_text("age is 31, colour is red, label is yes", card.columns, card.numeric)
    assert reason is None and record == {"age": "31", "colour": "red", "label": "yes"}


def test_utility_runs_on_tables_without_the_dropped_column(tmp_path):
    card = _card(tmp_path)
    frame = pd.DataFrame({"age": range(20, 60), "colour": ["red", "blue"] * 20,
                          "label": (["yes", "no", "no", "yes"] * 10)})
    out = score_utility(card, frame.iloc[:30], frame.iloc[30:])
    assert "primary" in out
