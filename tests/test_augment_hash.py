"""The augmented-frame helper and its order-invariant hash (protocol §6 step 1).

The helper must reproduce the vanilla augmentation exactly -- the same call with
the same arguments -- so it is checked against a direct call of
``smote.generate_smote_synthetic``, and the hash is checked to be invariant to
the row shuffle ``pretrain.py`` applies but sensitive to any value change.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
import pytest

from assoc.augment import (
    DYNAMIC_N_AUG,
    augmented_frame,
    augmented_frame_fingerprint,
    frame_fingerprint,
    integer_columns,
    n_aug_for,
    smote_rows,
    vanilla_training_frame,
)
from assoc.paths import REPO


@pytest.fixture
def frame():
    rng = np.random.default_rng(0)
    return pd.DataFrame(
        {
            "count": rng.integers(0, 40, size=60).astype("int64"),
            "amount": rng.normal(10, 3, size=60),
            "group": rng.choice(["a", "b", "c"], size=60),
            "label": rng.choice(["yes", "no"], size=60),
        }
    )


def _direct_smote(frame: pd.DataFrame, n_samples: int, random_state: int) -> pd.DataFrame:
    """The vanilla call, made here exactly as the two scripts make it."""
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    state = np.random.get_state()
    try:
        from smote import generate_smote_synthetic

        columns = [c for c in frame.columns if frame[c].dtype in ["int64", "int32", "int16", "int8"]]
        return generate_smote_synthetic(
            frame, n_samples=n_samples, integer_columns=columns, random_state=random_state
        )
    finally:
        np.random.set_state(state)


def test_integer_columns_match_the_vanilla_rule(frame):
    assert integer_columns(frame) == ["count"]


def test_smote_rows_equal_a_direct_vanilla_call(frame):
    ours = smote_rows(frame, 25, 43)
    theirs = _direct_smote(frame, 25, 43)
    pd.testing.assert_frame_equal(ours.reset_index(drop=True), theirs.reset_index(drop=True))


def test_augmented_frame_equals_train_plus_a_direct_call(frame):
    seed = 2
    count = n_aug_for(len(frame), DYNAMIC_N_AUG)
    augmented, synthetic = augmented_frame(frame, seed, DYNAMIC_N_AUG)
    expected = pd.concat([frame, _direct_smote(frame, count, 42 + seed)], ignore_index=True)
    pd.testing.assert_frame_equal(augmented, expected)
    assert len(synthetic) == count
    assert count == 30 * len(frame)          # 60 rows -> suggest_synthetic_count gives 30N


def test_fingerprint_matches_a_frame_built_from_a_direct_call(frame):
    seed = 1
    count = n_aug_for(len(frame), DYNAMIC_N_AUG)
    expected = pd.concat([frame, _direct_smote(frame, count, 42 + seed)], ignore_index=True)
    assert augmented_frame_fingerprint(frame, seed) == frame_fingerprint(expected)


def test_fingerprint_is_order_invariant(frame):
    shuffled = frame.sample(frac=1, random_state=42 + 7).reset_index(drop=True)
    assert frame_fingerprint(shuffled) == frame_fingerprint(frame)


def test_fingerprint_sees_a_changed_value(frame):
    changed = frame.copy()
    changed.loc[0, "amount"] = changed.loc[0, "amount"] + 1e-9
    assert frame_fingerprint(changed) != frame_fingerprint(frame)


def test_fingerprint_sees_a_changed_column_order(frame):
    reordered = frame[["label", "group", "amount", "count"]]
    assert frame_fingerprint(reordered) != frame_fingerprint(frame)


def test_fingerprint_sees_a_duplicated_row(frame):
    duplicated = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
    assert frame_fingerprint(duplicated) != frame_fingerprint(frame)


def test_fingerprint_handles_missing_values():
    a = pd.DataFrame({"x": [1.0, np.nan], "y": ["p", None]})
    b = pd.DataFrame({"x": [np.nan, 1.0], "y": [None, "p"]})
    assert frame_fingerprint(a) == frame_fingerprint(b)


def test_vanilla_training_frame_drops_the_source_label(tmp_path):
    path = tmp_path / "rows.csv"
    pd.DataFrame(
        {"a": [1, 2, 3], "b": ["x", "y", "z"], "SOURCE_LABEL": ["train", "train", "test"]}
    ).to_csv(path, index=False)
    frame = vanilla_training_frame(path)
    assert list(frame.columns) == ["a", "b"]
    assert len(frame) == 2
    assert frame["a"].dtype == "int64"
