"""The generic data loader (protocol §13 G2; §3 is its instance for the reference dataset).

Everything dataset-specific comes from the card. The steps are G2's, in order:

1. read the card's source files in reading order, check their sha256, drop ``SOURCE_LABEL``;
2. remove ``drop_columns``;
3. apply the NA markers and the value fixes, then drop every row with a missing value;
4. apply ``target_classes`` (merge, rename, drop);
5. put the columns in the card's order;
6. apply S17 (whole-number numerics as integers, ``text_codes`` as text codes);
7. split with the card's ``split`` values (S04-S06);
8. compare every count with the card's ``expected`` values and stop on a mismatch.
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .cards import Card, CardError, sha256_file
from .paths import REPO

SOURCE_LABEL = "SOURCE_LABEL"

# Count keys the loader computes; a card's `expected` may use any subset.
COUNT_KEYS = (
    "raw_rows",
    "rows_with_na",
    "rows_dropped_by_target_classes",
    "clean_rows",
    "class_counts",
    "pool_rows",
    "test_rows",
)


class DataError(ValueError):
    """The prepared data does not match the card."""


# --------------------------------------------------------------------- reading
def _reader_options(card: Card) -> dict:
    reader = card.reader
    header = reader.get("header", "none")
    opts: dict[str, Any] = {
        "skipinitialspace": bool(reader.get("skipinitialspace", False)),
        "na_values": card.na_values or None,
        "keep_default_na": True,
    }
    if reader.get("sep"):
        opts["sep"] = reader["sep"]
    if header in ("none", None):
        opts["header"] = None
        opts["names"] = list(reader.get("names") or card.source_columns)
    else:
        opts["header"] = 0
    return opts


def _skip_first_line_for(card: Card, member: str) -> bool:
    targets = card.reader.get("skip_first_line") or []
    if isinstance(targets, bool):
        return targets
    return member in list(targets)


def read_source(card: Card, repo: Path = REPO, *, verify_sha256: bool = True) -> pd.DataFrame:
    """Step 1: read every source file in order and concatenate them."""
    opts = _reader_options(card)
    frames: list[pd.DataFrame] = []

    for entry in card.source_files:
        path = Path(entry["path"])
        if not path.is_absolute():
            path = repo / path
        if not path.exists():
            raise DataError(f"source file missing: {path}")
        if verify_sha256:
            actual = sha256_file(path)
            if actual != entry["sha256"]:
                raise DataError(
                    f"sha256 mismatch for {path}\n  card:   {entry['sha256']}\n  actual: {actual}"
                )
        members = entry.get("members")
        if path.suffix.lower() == ".zip":
            if not members:
                raise DataError(f"{path} is a zip archive, so the card must list its 'members'")
            with zipfile.ZipFile(path) as zf:
                for member in members:
                    raw = zf.read(member)
                    frames.append(
                        pd.read_csv(
                            io.BytesIO(raw),
                            skiprows=1 if _skip_first_line_for(card, member) else 0,
                            **opts,
                        )
                    )
        else:
            if members:
                raise DataError(f"{path} is not a zip archive, so the card must not list 'members'")
            frames.append(
                pd.read_csv(
                    path,
                    skiprows=1 if _skip_first_line_for(card, path.name) else 0,
                    **opts,
                )
            )

    df = pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0].reset_index(drop=True)
    if SOURCE_LABEL in df.columns:
        df = df.drop(columns=[SOURCE_LABEL])
    return df


# ---------------------------------------------------------------- transforming
def _apply_value_fixes(df: pd.DataFrame, card: Card) -> pd.DataFrame:
    """Step 3: per-column value maps and suffix strips."""
    for fix in card.value_fixes:
        col = fix["column"]
        if col not in df.columns:
            raise DataError(f"value_fixes names {col!r}, which is not in the source")
        if "strip_suffix" in fix:
            suffix = str(fix["strip_suffix"])
            series = df[col].astype("string").str.strip()
            stripped = series.str.removesuffix(suffix).str.strip()
            df[col] = stripped.where(series.notna(), other=pd.NA).astype(object)
        else:
            mapping = dict(fix["map"])
            df[col] = df[col].map(lambda v: mapping.get(v, v))
    return df


def _apply_target_classes(df: pd.DataFrame, card: Card) -> tuple[pd.DataFrame, int]:
    """Step 4: merge or rename target classes, then drop the rows of dropped classes."""
    mapping = card.target_classes
    if not mapping:
        return df, 0
    target = card.target
    before = len(df)
    mapped = df[target].map(lambda v: mapping.get(v, None) if v in mapping else None)
    keep = mapped.notna()
    unknown = sorted({str(v) for v in df.loc[~keep, target].unique()})
    df = df.loc[keep].copy()
    df[target] = mapped.loc[keep].values
    if unknown:
        # Dropping is intended: the card lists the classes it keeps.
        pass
    return df.reset_index(drop=True), before - len(df)


def _is_whole(series: pd.Series) -> bool:
    values = series.to_numpy(dtype="float64", copy=False)
    return bool(np.isfinite(values).all() and np.all(np.mod(values, 1) == 0))


def apply_value_representation(df: pd.DataFrame, card: Card) -> pd.DataFrame:
    """Step 6 (S17, §13 G2).

    ``text_codes`` columns become ``c`` + the integer code, so the vanilla code
    treats them as categorical. Numeric columns whose values are all whole
    numbers become integers. Everything else is left as it was read.
    """
    dropped = set(card.drop_columns)          # typed in the card, already removed in step 2
    for col in (c for c in card.text_codes if c not in dropped):
        numeric = pd.to_numeric(df[col], errors="coerce")
        if numeric.isna().any():
            bad = df.loc[numeric.isna(), col].unique()[:5]
            raise DataError(f"text_codes column {col!r} has non-numeric values, e.g. {list(bad)}")
        if not _is_whole(numeric):
            bad = numeric[np.mod(numeric.to_numpy(dtype='float64'), 1) != 0].unique()[:5]
            raise DataError(
                f"text_codes column {col!r} has values that are not whole numbers, e.g. {list(bad)}"
            )
        df[col] = ("c" + numeric.astype("int64").astype(str)).astype(object)

    for col in (c for c in card.numeric if c not in dropped):
        numeric = pd.to_numeric(df[col], errors="coerce")
        if numeric.isna().any():
            bad = df.loc[numeric.isna(), col].unique()[:5]
            raise DataError(f"numeric column {col!r} has values that do not parse, e.g. {list(bad)}")
        df[col] = numeric.astype("int64") if _is_whole(numeric) else numeric.astype("float64")
    return df


def clean_frame(card: Card, repo: Path = REPO, *, verify_sha256: bool = True) -> tuple[pd.DataFrame, dict]:
    """Steps 1-6. Returns the clean frame and the counts measured along the way."""
    df = read_source(card, repo, verify_sha256=verify_sha256)
    counts: dict[str, Any] = {"raw_rows": int(len(df))}

    # step 2
    if card.drop_columns:
        df = df.drop(columns=[c for c in card.drop_columns if c in df.columns])

    # step 3
    df = _apply_value_fixes(df, card)
    counts["rows_with_na"] = int(df.isna().any(axis=1).sum())
    df = df.dropna().reset_index(drop=True)

    # step 4
    df, dropped = _apply_target_classes(df, card)
    counts["rows_dropped_by_target_classes"] = int(dropped)

    # step 5
    expected_columns = card.columns            # card order, drop_columns already removed
    missing = [c for c in expected_columns if c not in df.columns]
    extra = [c for c in df.columns if c not in expected_columns]
    if missing or extra:
        raise DataError(
            f"the source columns do not match the card: missing={missing}, unexpected={extra}"
        )
    df = df[expected_columns]

    # step 6
    df = apply_value_representation(df, card)

    counts["clean_rows"] = int(len(df))
    if card.target_type != "regression":
        counts["class_counts"] = {
            str(k): int(v) for k, v in df[card.target].value_counts().items()
        }
    return df, counts


def read_table(path: str | Path, card: Card) -> pd.DataFrame:
    """Read a prepared CSV with the card's types, so values never change on a round trip.

    Categorical columns are read as text (a categorical column stored as digits
    must not become an integer), numeric columns are left to pandas and then
    coerced by S17. ``SOURCE_LABEL`` is dropped (S08).
    """
    present = pd.read_csv(path, nrows=0).columns
    dtypes = {c: "string" for c in card.categorical if c in present}
    df = pd.read_csv(path, dtype=dtypes)
    if SOURCE_LABEL in df.columns:
        df = df.drop(columns=[SOURCE_LABEL])
    for col in card.categorical:
        if col in df.columns:
            df[col] = df[col].astype(object)
    return df


# -------------------------------------------------------------------- splitting
def pool_and_test(clean: pd.DataFrame, card: Card) -> tuple[pd.DataFrame, pd.DataFrame]:
    """S04: one split for every seed, so the test rows never move."""
    pool, test = train_test_split(
        clean, test_size=card.test_size, random_state=card.random_state
    )
    return pool, test


def seed_split(pool: pd.DataFrame, card: Card, seed: int) -> tuple[pd.DataFrame, list[int], list[int]]:
    """S05-S06: the training rows for ``seed``, and the mining/validation indices into them."""
    n_train = int(card.n_train)
    if len(pool) < n_train:
        raise DataError(f"the pool has {len(pool)} rows, fewer than n_train={n_train}")
    train = pool.sample(n=n_train, random_state=seed).reset_index(drop=True)
    mine, val = train_test_split(train, test_size=0.5, random_state=seed)
    return train, [int(i) for i in mine.index], [int(i) for i in val.index]


def check_expected(counts: dict, card: Card) -> list[str]:
    """Step 8. Returns the mismatches as readable lines (empty when everything matches)."""
    problems: list[str] = []
    for key, want in card.expected.items():
        if key not in COUNT_KEYS:
            problems.append(f"expected.{key}: unknown count; the loader computes {list(COUNT_KEYS)}")
            continue
        got = counts.get(key)
        if key == "class_counts":
            want = {str(k): int(v) for k, v in dict(want).items()}
            got = {} if got is None else dict(got)
            if want != got:
                problems.append(f"expected.class_counts {want} != actual {got}")
            continue
        if int(want) != int(got if got is not None else -1):
            problems.append(f"expected.{key} {want} != actual {got}")
    return problems
