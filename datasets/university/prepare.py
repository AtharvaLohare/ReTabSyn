"""Prepare the university dataset.

The raw CSV is supplied rather than downloaded (it is tracked under source/,
since it cannot be regenerated). This file holds only the university-specific
cleaning; splitting, target placement and FD stats come from dataset_utils.

    python datasets/university/prepare.py
"""

import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dataset_utils import (  # noqa: E402
    add_source_label, load_dataset_config, move_target_last, write_dataset,
)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace and drop exact duplicate rows.

    `grade` is stored padded to two characters ('B ', 'A ', 'C '), affecting
    5089 rows. GReaT's serializer calls str(value).strip() anyway, so the model
    would never see the padding; stripping here keeps the stored CSV and the
    model's view of it identical rather than silently divergent.
    """
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].str.strip()

    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    if before != len(df):
        print(f"Dropped {before - len(df)} exact duplicate rows; {len(df)} remain")
    return df


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()

    cfg = load_dataset_config("university")
    target = cfg["target"]

    src = os.path.join(cfg["_dir"], cfg["source"]["path"])
    df = pd.read_csv(src)
    print(f"Read {src}: {df.shape}")

    df = clean(df)
    df = move_target_last(df, target)
    print(f"Columns ({len(df.columns)}), target last: {list(df.columns)}")

    # The declared split sizes assume the original row count; after dropping
    # duplicates the totals no longer add up, so scale the test count to keep
    # the declared ratio rather than silently over-drawing.
    split = dict(cfg["split"])
    declared_total = split.get("train_num", 0) + split.get("test_num", 0)
    if declared_total and declared_total != len(df):
        ratio = split["test_num"] / declared_total
        split["test_num"] = int(round(len(df) * ratio))
        print(f"Declared split was {declared_total} rows; data has {len(df)}. "
              f"Keeping the ratio -> test_num={split['test_num']}")

    full = add_source_label(df, target, split)

    sub_n = cfg["outputs"].get("subsample_size")
    frames = {"university.csv": full}
    if sub_n:
        sub = df.sample(n=min(sub_n, len(df)),
                        random_state=split.get("random_state", 42)).reset_index(drop=True)
        sub_split = dict(split)
        sub_split.pop("train_num", None)
        sub_split["test_num"] = int(round(len(sub) * (split["test_num"] / len(df))))
        frames[f"university_{sub_n // 1000}k.csv"] = add_source_label(sub, target, sub_split)

    write_dataset(frames, cfg, cfg["fds"], primary=cfg["outputs"]["primary"])


if __name__ == "__main__":
    main()
