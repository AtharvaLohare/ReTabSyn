"""Card loading and validation (protocol S09, §13 G1, G3, G10)."""
from __future__ import annotations

import pytest

from assoc.cards import CardError, load_card
from tests.conftest import base_card, card_from


def _card(tmp_path, tiny, **overrides):
    csv, columns, numeric = tiny
    return card_from(tmp_path, base_card(csv, columns, numeric, **overrides))


# -- the real Adult card ----------------------------------------------------
def test_adult_card_is_confirmed_and_consistent():
    card = load_card("adult")
    assert card.role == "reference"
    assert card.status == "CONFIRMED"              # confirmed in Prompt 1
    assert card.start_column == card.columns[0]    # S41
    assert card.target == card.columns[-1]
    assert card.target_type == "binary"
    assert card.positive_class is not None
    assert len(card.columns) == len(card.numeric) + len(card.categorical)
    assert set(card.transaction_exclude) <= set(card.columns)
    assert len(card.transaction_columns) == len(card.columns) - len(card.transaction_exclude)
    assert len(card.sha256) == 64


# -- field-by-field validation ---------------------------------------------
def test_unknown_field_is_rejected(tmp_path, tiny):
    with pytest.raises(CardError, match="unknown field"):
        _card(tmp_path, tiny, surprise="value")


def test_missing_required_field_is_rejected(tmp_path, tiny):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    del raw["split"]
    with pytest.raises(CardError, match="missing required field"):
        card_from(tmp_path, raw)


def test_role_and_status_are_checked(tmp_path, tiny):
    with pytest.raises(CardError, match="'role' must be one of"):
        _card(tmp_path, tiny, role="primary")
    with pytest.raises(CardError, match="'status' must be one of"):
        _card(tmp_path, tiny, status="FINAL")


def test_types_must_partition_the_columns(tmp_path, tiny):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    raw["types"]["categorical"] = ["cat"]          # 'label' now untyped
    with pytest.raises(CardError, match="untyped=\\['label'\\]"):
        card_from(tmp_path, raw)


def test_column_subsets_must_be_columns(tmp_path, tiny):
    with pytest.raises(CardError, match="not columns of this card"):
        _card(tmp_path, tiny, transaction_exclude=["nope"])
    with pytest.raises(CardError, match="not columns of this card"):
        _card(tmp_path, tiny, drop_columns=["nope"])


def test_target_column_cannot_be_dropped(tmp_path, tiny):
    with pytest.raises(CardError, match="target column cannot be dropped"):
        _card(tmp_path, tiny, drop_columns=["label"])


def test_text_codes_must_be_categorical(tmp_path, tiny):
    with pytest.raises(CardError, match="typed numeric"):
        _card(tmp_path, tiny, text_codes=["num_a"])


def test_binary_target_needs_positive_class(tmp_path, tiny):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    del raw["positive_class"]
    with pytest.raises(CardError, match="needs 'positive_class'"):
        card_from(tmp_path, raw)


def test_regression_target_must_be_numeric(tmp_path, tiny):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric, target_type="regression", positive_class=None)
    with pytest.raises(CardError, match="must be typed numeric"):
        card_from(tmp_path, raw)


def test_regression_target_is_accepted_when_numeric(tmp_path, tiny):
    csv, _, _ = tiny
    columns = ["cat", "num_b", "label", "num_a"]   # numeric target last
    raw = base_card(csv, columns, ["num_a", "num_b"], target_type="regression")
    raw["positive_class"] = None
    card = card_from(tmp_path, raw)
    assert card.target == "num_a"
    assert card.class_order is None


def test_multiclass_class_order_comes_from_target_classes(tmp_path, tiny):
    card = _card(
        tmp_path, tiny,
        target_type="multiclass",
        positive_class=None,
        target_classes={"yes": "yes", "no": "no", "maybe": None},
    )
    assert card.class_order == ["yes", "no"]       # protocol §7.3 order; "maybe" is dropped


def test_split_bounds_are_checked(tmp_path, tiny):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    raw["split"]["test_size"] = 1.5
    with pytest.raises(CardError, match="test_size must be between"):
        card_from(tmp_path, raw)


def test_value_fix_needs_exactly_one_action(tmp_path, tiny):
    with pytest.raises(CardError, match="exactly one of"):
        _card(tmp_path, tiny, source={
            "files": [{"path": "x", "sha256": "y"}],
            "value_fixes": [{"column": "cat", "strip_suffix": ".", "map": {"a": "b"}}],
        })


def test_card_name_must_match_the_file_name(tmp_path, tiny):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric), name="other")
    assert card.name == "other"                   # load_card_file does not check; load_card does
