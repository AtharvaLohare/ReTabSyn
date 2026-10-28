"""The sampler's strict parser, order logging and settings (protocol §6 steps 3-6).

Hand-written generated texts, for the reference card and for one other card
(``BRFSS``, whose categorical columns are stored as text codes, so a value that
looks numeric must stay text).
"""
from __future__ import annotations

import types

import pandas as pd
import pytest

from assoc.cards import load_card
from assoc.sample import (
    SETTING_VALUES,
    apply_setting,
    order_frame,
    parse_text,
    sampling_seed,
    typed_frame,
)

# One Adult row, written in a shuffled column order, as be_great serializes it.
ADULT_TEXT = (
    "workclass is Private, capital-loss is 0, capital-gain is 0, "
    "marital-status is Married-civ-spouse, hours-per-week is 40, fnlwgt is 200569, "
    "education is HS-grad, relationship is Wife, race is White, education-num is 9, "
    "age is 46, native-country is United-States, occupation is Sales, sex is Female, "
    "income is <=50K,"
)
ADULT_VALUES = {
    "age": "46", "workclass": "Private", "fnlwgt": "200569", "education": "HS-grad",
    "education-num": "9", "marital-status": "Married-civ-spouse", "occupation": "Sales",
    "relationship": "Wife", "race": "White", "sex": "Female", "capital-gain": "0",
    "capital-loss": "0", "hours-per-week": "40", "native-country": "United-States",
    "income": "<=50K",
}
ADULT_ORDER = [
    "workclass", "capital-loss", "capital-gain", "marital-status", "hours-per-week",
    "fnlwgt", "education", "relationship", "race", "education-num", "age",
    "native-country", "occupation", "sex", "income",
]


@pytest.fixture(scope="module")
def adult():
    return load_card("adult")


@pytest.fixture(scope="module")
def other():
    """A second card: text-coded categoricals and float numerics."""
    return load_card("BRFSS")


def parse(card, text):
    return parse_text(text, card.columns, card.numeric)


def serialize(values: dict, order) -> str:
    return ", ".join(f"{col} is {values[col]}" for col in order) + ","


# ------------------------------------------------------------------ the parser
def test_valid_row_is_parsed_with_its_order(adult):
    record, order, reason = parse(adult, ADULT_TEXT)
    assert reason is None
    assert record == ADULT_VALUES
    assert order == ADULT_ORDER
    assert sorted(order) == sorted(adult.columns)


def test_a_missing_column_is_a_failure(adult):
    values = {k: v for k, v in ADULT_VALUES.items() if k != "race"}
    text = serialize(values, [c for c in ADULT_ORDER if c != "race"])
    record, order, reason = parse(adult, text)
    assert reason == "missing_columns"
    assert "race" not in record and len(record) == 14


def test_truncated_text_is_a_failure(adult):
    record, order, reason = parse(adult, ADULT_TEXT[: ADULT_TEXT.index("race is")])
    assert reason == "missing_columns"
    assert order == ADULT_ORDER[:8]          # everything written before the cut
    assert record["relationship"] == "Wife"


def test_the_literal_none_is_a_failure(adult):
    values = dict(ADULT_VALUES, occupation="None")
    record, order, reason = parse(adult, serialize(values, ADULT_ORDER))
    assert reason == "none_value"


def test_an_unparsable_numeric_value_is_a_failure(adult):
    values = dict(ADULT_VALUES, age="forty-six")
    record, order, reason = parse(adult, serialize(values, ADULT_ORDER))
    assert reason == "numeric_unparsable"


@pytest.mark.parametrize("text", ["4E2106", "1e400", "-1e400", "inf", "-inf", "nan"])
def test_a_numeric_value_that_is_not_finite_is_a_failure(adult, text):
    """`float()` accepts all of these; `pd.to_numeric` does not, and job 42909
    crashed building samples.csv after the row parser had let "4E2106" through
    (2026-10-25). A row is valid only when every numeric column is finite."""
    values = dict(ADULT_VALUES, age=text)
    record, order, reason = parse(adult, serialize(values, ADULT_ORDER))
    assert reason == "numeric_unparsable"


@pytest.mark.parametrize("text", ["8_9", "1_000", "4_2E1"])
def test_digit_separators_are_a_failure(adult, text):
    """`float("8_9")` is 89 (digit separators), but `pd.to_numeric` refuses it, and job
    43293 (bank B/model seed 0) crashed building samples.csv on "8_9" (2026-10-28)."""
    values = dict(ADULT_VALUES, age=text)
    record, order, reason = parse(adult, serialize(values, ADULT_ORDER))
    assert reason == "numeric_unparsable"


def test_a_table_of_accepted_rows_always_types(adult):
    """What the crash really showed: the parser and `typed_frame` must agree."""
    rows, orders = [], []
    for text in ("38", "4E2106", "0", "nan", "8_9", "17"):
        values = dict(ADULT_VALUES, age=text)
        record, order, reason = parse(adult, serialize(values, ADULT_ORDER))
        if reason is None:
            rows.append(record)
            orders.append(order)
    assert len(rows) == 3
    frame = typed_frame(rows, adult)
    assert list(frame["age"]) == [38, 0, 17]


def test_a_non_numeric_categorical_value_is_fine(adult):
    values = dict(ADULT_VALUES, occupation="Machine-op-inspct")
    record, order, reason = parse(adult, serialize(values, ADULT_ORDER))
    assert reason is None
    assert record["occupation"] == "Machine-op-inspct"


def test_the_first_occurrence_of_a_column_wins(adult):
    text = "age is 46, " + ADULT_TEXT.replace("age is 46, ", "")
    record, order, reason = parse(adult, text + " age is 99,")
    assert reason is None
    assert record["age"] == "46"
    assert order.count("age") == 1
    assert order[0] == "age"


def test_unknown_fields_are_ignored(adult):
    text = "banana is 3, " + ADULT_TEXT + " nonsense,"
    record, order, reason = parse(adult, text)
    assert reason is None
    assert order == ADULT_ORDER


def test_an_empty_text_is_a_failure(adult):
    record, order, reason = parse(adult, "")
    assert reason == "missing_columns"
    assert record == {} and order == []


# ------------------------------------------------------- the second card
def test_text_coded_columns_stay_text(other):
    values = {}
    for col in other.columns:
        values[col] = "7.5" if col in set(other.numeric) else "c2"
    values[other.target] = "Yes"
    record, order, reason = parse(other, serialize(values, other.columns))
    assert reason is None
    assert order == list(other.columns)
    frame = typed_frame([record], other)
    assert list(frame.columns) == list(other.columns)
    for col in other.text_codes:
        assert frame[col].iloc[0] == "c2"
    for col in other.numeric:
        assert frame[col].iloc[0] == 7.5


def test_a_coded_column_that_looks_numeric_is_not_coerced(other):
    coded = other.text_codes[0]
    values = {}
    for col in other.columns:
        values[col] = "3" if col in set(other.numeric) else "c1"
    values[coded] = "2"                      # a bare code, as a sloppy model might write it
    values[other.target] = "No"
    record, order, reason = parse(other, serialize(values, other.columns))
    assert reason is None
    frame = typed_frame([record], other)
    assert frame[coded].iloc[0] == "2"
    assert frame[coded].dtype == object


def test_a_missing_numeric_column_fails_on_the_second_card(other):
    numeric = other.numeric[0]
    order = [c for c in other.columns if c != numeric]
    values = {c: ("5" if c in set(other.numeric) else "c2") for c in order}
    record, _, reason = parse(other, serialize(values, order))
    assert reason == "missing_columns"


# -------------------------------------------------------------- the outputs
def test_typed_frame_uses_the_card_order_and_types(adult):
    record, _, _ = parse(adult, ADULT_TEXT)
    frame = typed_frame([record, record], adult)
    assert list(frame.columns) == adult.columns
    for col in adult.numeric:
        assert frame[col].dtype == "int64", col
    assert frame["income"].iloc[0] == "<=50K"


def test_typed_frame_keeps_fractional_numerics_as_floats(adult):
    record, _, _ = parse(adult, ADULT_TEXT.replace("age is 46", "age is 46.5"))
    frame = typed_frame([record], adult)
    assert frame["age"].dtype == "float64"
    assert frame["age"].iloc[0] == 46.5


def test_order_frame_is_one_row_per_sample(adult):
    _, order, _ = parse(adult, ADULT_TEXT)
    frame = order_frame([order, list(reversed(order))], adult)
    assert list(frame.columns) == [f"pos_{i}" for i in range(len(adult.columns))]
    assert frame.iloc[0].tolist() == ADULT_ORDER
    assert frame.iloc[1].tolist() == list(reversed(ADULT_ORDER))


# -------------------------------------------------------------- the settings
def test_the_two_settings_are_s40():
    assert SETTING_VALUES["model"] == {"temperature": 1.0, "top_k": 0, "top_p": 1.0}
    assert SETTING_VALUES["default"] == {"temperature": 0.7, "top_k": 50, "top_p": 1.0}


@pytest.mark.parametrize("setting", ["model", "default"])
def test_apply_setting_writes_the_generation_config(setting):
    stub = types.SimpleNamespace(
        model=types.SimpleNamespace(
            generation_config=types.SimpleNamespace(
                do_sample=False, temperature=0.7, top_k=50, top_p=0.9, num_beams=1
            )
        )
    )
    effective = apply_setting(stub, setting)
    wanted = SETTING_VALUES[setting]
    assert effective["top_k"] == wanted["top_k"]
    assert effective["temperature"] == wanted["temperature"]
    assert effective["top_p"] == 1.0
    assert effective["do_sample"] is True
    assert effective["pad_token_id"] == 50256
    config = stub.model.generation_config
    assert (config.top_k, config.temperature, config.top_p) == (
        wanted["top_k"], wanted["temperature"], 1.0
    )


def test_sampling_seeds_are_fixed_and_distinct():
    seeds = {
        (s, stage, setting): sampling_seed(s, stage, setting)
        for s in (0, 1, 2)
        for stage in ("A", "B", "Blib", "C")
        for setting in ("model", "default")
    }
    assert len(set(seeds.values())) == len(seeds)        # one seed per (seed, model, setting)
    assert sampling_seed(0, "A", "model") == sampling_seed(0, "A", "model")
    assert sampling_seed(0, "A", "model") == 7000
    assert sampling_seed(2, "B", "default") == 7000 + 2000 + 100 + 10
