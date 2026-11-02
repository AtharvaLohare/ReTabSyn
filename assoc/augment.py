"""The SMOTE-augmented training frame, as the vanilla scripts build it.

Protocol §6 step 1 and §13 G5/G7. The profiler needs it for the SMOTE check and
for the S42/S46 token counts; ``assoc/sample.py`` will need the same frame
(roadmap B3). Nothing here changes vanilla behaviour: the rules below are read
from ``pretrain.py:78-105`` and ``DPOFeatureAndTarget.py:353-380``, with
``suggest_synthetic_count`` from ``DPOUtils.py:51-75``.
"""
from __future__ import annotations

import hashlib
import math
import sys
from typing import Sequence

import numpy as np
import pandas as pd

from .cards import DYNAMIC_N_AUG  # the vanilla flag value for the dynamic strategy (S33)
from .paths import REPO

INTEGER_DTYPES = ("int64", "int32", "int16", "int8")
SERIALIZED_SEPARATOR = ", "
MAX_LENGTH_FACTOR = 1.3          # S42
GPT2_CONTEXT = 1024              # S46


def vanilla_training_frame(path) -> pd.DataFrame:
    """The training rows exactly as the vanilla scripts read them.

    ``pd.read_csv`` with no dtype hints, then the ``SOURCE_LABEL`` split
    (``pretrain.py:64-71``, ``DPOFeatureAndTarget.py:338-343``). Reading the
    prepared CSV this way reproduces the dtypes the loader wrote (S17), which is
    what makes the integer-column list and the frame hash comparable.
    """
    from .data import SOURCE_LABEL

    data = pd.read_csv(path)
    if SOURCE_LABEL in data.columns:
        data = data[data[SOURCE_LABEL] == "train"].drop(columns=[SOURCE_LABEL])
    return data.reset_index(drop=True)


def integer_columns(df: pd.DataFrame) -> list[str]:
    """Every integer-dtype column, exactly as both vanilla scripts build the list."""
    return [c for c in df.columns if df[c].dtype in INTEGER_DTYPES]


def suggest_synthetic_count(n_rows: int) -> int:
    """``DPOUtils.suggest_synthetic_count``, by row count (N <= 1000 gives 5N)."""
    if n_rows <= 128:
        return n_rows * 30
    if n_rows <= 256:
        return n_rows * 10
    if n_rows <= 1000:
        return n_rows * 5
    return n_rows


def n_aug_for(n_rows: int, n_aug: int = DYNAMIC_N_AUG) -> int:
    """Resolve a ``--N_aug`` value the way the vanilla scripts do."""
    if n_aug == DYNAMIC_N_AUG:
        return suggest_synthetic_count(n_rows)
    if n_aug < 0:
        return n_rows * abs(n_aug)
    return n_aug


def smote_rows(train: pd.DataFrame, n_samples: int, random_state: int) -> pd.DataFrame:
    """Call the vanilla ``smote.generate_smote_synthetic`` with the vanilla arguments.

    ``import smote`` prints an example and reseeds NumPy to 42 (quirk #13), so
    the NumPy state is saved and restored around it.
    """
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    state = np.random.get_state()
    try:
        from smote import generate_smote_synthetic

        return generate_smote_synthetic(
            train,
            n_samples=n_samples,
            integer_columns=integer_columns(train),
            random_state=random_state,
        )
    finally:
        np.random.set_state(state)


def augmented_frame(
    train: pd.DataFrame, seed: int, n_aug: int = DYNAMIC_N_AUG
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Protocol §6 step 1: ``(augmented, smote_only)`` for ``seed``.

    The SMOTE seed is ``42 + seed``, because the vanilla scripts pass
    ``random_state=42 + args.test_idx`` and the protocol sets ``--test_idx s``.
    """
    count = n_aug_for(len(train), n_aug)
    if count <= 0:
        return train.reset_index(drop=True), train.iloc[0:0].copy()
    synthetic = smote_rows(train, count, 42 + int(seed))
    return pd.concat([train, synthetic], ignore_index=True), synthetic


# ------------------------------------------------- order-invariant frame hash
FIELD_SEP = "\x1f"          # between the cells of one row
RECORD_SEP = "\x1e"         # between rows, and after the column header
NULL_CELL = "\x00"          # a missing value


def _cell(value) -> str:
    """One cell as text, deterministically and without losing float precision."""
    if isinstance(value, np.generic):
        value = value.item()
    if value is None:
        return NULL_CELL
    if isinstance(value, float):
        return NULL_CELL + "nan" if math.isnan(value) else repr(value)
    try:
        if value is pd.NA or pd.isna(value):
            return NULL_CELL
    except (TypeError, ValueError):
        pass
    return str(value)


def frame_fingerprint(df: pd.DataFrame) -> str:
    """Order-invariant sha256 of a frame's contents (protocol §6 step 1).

    The rows are sorted canonically before hashing, so the shuffle
    ``pretrain.py`` applies cannot change the value; the column names and their
    order are part of the hash, because the generator's column order matters.
    """
    columns = [str(c) for c in df.columns]
    rows = sorted(
        FIELD_SEP.join(_cell(v) for v in row)
        for row in df.itertuples(index=False, name=None)
    )
    digest = hashlib.sha256()
    digest.update((FIELD_SEP.join(columns) + RECORD_SEP).encode("utf-8"))
    for row in rows:
        digest.update((row + RECORD_SEP).encode("utf-8"))
    return digest.hexdigest()


def augmented_frame_fingerprint(train: pd.DataFrame, seed: int, n_aug: int = DYNAMIC_N_AUG) -> str:
    """The hash recorded in A's, B's and every sampler's manifest."""
    augmented, _ = augmented_frame(train, seed, n_aug)
    return frame_fingerprint(augmented)


def serialize_row(row: pd.Series) -> str:
    """One row as GReaT serializes it: ``col is value`` joined with ", "."""
    return SERIALIZED_SEPARATOR.join(f"{col} is {row[col]}" for col in row.index)


def serialize_rows(df: pd.DataFrame) -> list[str]:
    return [serialize_row(row) for _, row in df.iterrows()]


def token_counts(texts: Sequence[str], tokenizer) -> list[int]:
    return [len(tokenizer.encode(t)) for t in texts]


def max_length(longest_tokens: int, factor: float = MAX_LENGTH_FACTOR) -> int:
    """S42: ``ceil(factor * the largest token count)``."""
    return int(math.ceil(factor * longest_tokens))


def load_gpt2_tokenizer(name: str = "gpt2"):
    """The cached GPT-2 tokenizer (S31, S81: offline)."""
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(name)


def token_report(df: pd.DataFrame, tokenizer=None) -> dict:
    """S42/S46 for one frame: the longest serialized row and the resulting max_length."""
    tokenizer = tokenizer or load_gpt2_tokenizer()
    texts = serialize_rows(df)
    counts = token_counts(texts, tokenizer)
    longest = int(max(counts)) if counts else 0
    length = max_length(longest)
    worst = int(np.argmax(counts)) if counts else None
    return {
        "rows": int(len(df)),
        "longest_row_tokens": longest,
        "median_row_tokens": float(np.median(counts)) if counts else None,
        "max_length": int(length),
        "gpt2_context": GPT2_CONTEXT,
        "fits_context": bool(length <= GPT2_CONTEXT),
        "longest_row_index": worst,
    }
