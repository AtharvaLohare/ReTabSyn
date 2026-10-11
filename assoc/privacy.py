"""Privacy: distance to closest record and exact copies (protocol §7.4, S53).

* **DCR.** Each row becomes one-hot categoricals (categories taken from the
  training rows, so an unseen value is all zeros) plus numerics min-max scaled
  by the training rows. The distance is Euclidean to the nearest training row.
  Reported as the median and the 5th percentile.
* **Exact-copy share.** Rows identical to a training row in every column.
* **References.** The same two numbers for the test rows against the training
  rows (the holdout reference), and the copy share of the SMOTE-augmented frame.

Nothing here is dataset-specific (§13 G1).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .cards import Card

CHUNK = 2048


def _numeric_block(card: Card, train: pd.DataFrame, other: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Numeric columns, min-max scaled by the training rows."""
    cols = list(card.numeric)
    if not cols:
        return np.zeros((len(train), 0)), np.zeros((len(other), 0))
    a = train[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    b = other[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    low = np.nanmin(a, axis=0)
    high = np.nanmax(a, axis=0)
    span = np.where(high > low, high - low, 1.0)
    a = (a - low) / span
    b = (b - low) / span
    return np.nan_to_num(a), np.nan_to_num(b)


def _categorical_block(card: Card, train: pd.DataFrame, other: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Categorical columns, one-hot over the training categories (unseen: all zeros)."""
    blocks_a, blocks_b = [], []
    for col in card.categorical:
        categories = pd.Index(pd.unique(train[col].astype(str)))
        a = train[col].astype(str).to_numpy()
        b = other[col].astype(str).to_numpy()
        index = {value: i for i, value in enumerate(categories)}
        block_a = np.zeros((len(a), len(categories)))
        block_b = np.zeros((len(b), len(categories)))
        for row, value in enumerate(a):
            block_a[row, index[value]] = 1.0
        for row, value in enumerate(b):
            position = index.get(value)
            if position is not None:
                block_b[row, position] = 1.0
        blocks_a.append(block_a)
        blocks_b.append(block_b)
    if not blocks_a:
        return np.zeros((len(train), 0)), np.zeros((len(other), 0))
    return np.hstack(blocks_a), np.hstack(blocks_b)


def encode(card: Card, train: pd.DataFrame, other: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """The §7.4 representation of ``train`` and ``other``, fitted on ``train``."""
    num_a, num_b = _numeric_block(card, train, other)
    cat_a, cat_b = _categorical_block(card, train, other)
    return np.hstack([num_a, cat_a]), np.hstack([num_b, cat_b])


def closest_distances(card: Card, train: pd.DataFrame, other: pd.DataFrame) -> np.ndarray:
    """Euclidean distance from every row of ``other`` to its nearest training row."""
    a, b = encode(card, train, other)
    if len(b) == 0 or len(a) == 0:
        return np.array([])
    out = np.empty(len(b))
    square_a = (a ** 2).sum(axis=1)
    for start in range(0, len(b), CHUNK):
        block = b[start:start + CHUNK]
        d2 = square_a[None, :] - 2.0 * block @ a.T + (block ** 2).sum(axis=1)[:, None]
        out[start:start + len(block)] = np.sqrt(np.maximum(d2.min(axis=1), 0.0))
    return out


def _row_keys(card: Card, df: pd.DataFrame) -> pd.Series:
    """One comparable key per row: numerics as numbers, categoricals as text."""
    parts = []
    for col in card.columns:
        if col in set(card.numeric):
            values = pd.to_numeric(df[col], errors="coerce").map(
                lambda v: "" if pd.isna(v) else repr(float(v))
            )
        else:
            values = df[col].astype(str).str.strip()
        parts.append(values.astype(str))
    return pd.Series(["\x1f".join(row) for row in zip(*(p.to_numpy() for p in parts))],
                     index=df.index)


def exact_copy_share(card: Card, train: pd.DataFrame, other: pd.DataFrame) -> float:
    """Share of ``other`` rows identical to a training row in every column."""
    if len(other) == 0:
        return float("nan")
    keys = set(_row_keys(card, train))
    return float(_row_keys(card, other).isin(keys).mean())


def dcr_summary(card: Card, train: pd.DataFrame, other: pd.DataFrame) -> dict:
    distances = closest_distances(card, train, other)
    if distances.size == 0:
        return {"median": float("nan"), "p5": float("nan"), "rows": 0}
    return {
        "median": float(np.median(distances)),
        "p5": float(np.percentile(distances, 5)),
        "mean": float(np.mean(distances)),
        "zero_share": float(np.mean(distances == 0.0)),
        "rows": int(distances.size),
    }


def score_privacy(
    card: Card,
    train: pd.DataFrame,
    table: pd.DataFrame,
    *,
    test: pd.DataFrame | None = None,
    augmented: pd.DataFrame | None = None,
) -> dict:
    """§7.4 for one table, with the two reference values."""
    out = {
        "dcr": dcr_summary(card, train, table),
        "exact_copy_share": exact_copy_share(card, train, table),
        "train_rows": int(len(train)),
    }
    reference: dict = {}
    if test is not None:
        reference["holdout_dcr"] = dcr_summary(card, train, test)
        reference["holdout_exact_copy_share"] = exact_copy_share(card, train, test)
    if augmented is not None:
        reference["smote_augmented_exact_copy_share"] = exact_copy_share(card, train, augmented)
    if reference:
        out["reference"] = reference
    return out
