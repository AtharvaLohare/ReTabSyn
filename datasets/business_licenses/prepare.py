"""Prepare the business licenses dataset.

The CSV is supplied rather than downloaded. This file holds only the
dataset-specific handling; splitting, target placement and FD stats come from
dataset_utils.

    python datasets/business_licenses/prepare.py
"""

import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dataset_utils import (  # noqa: E402
    add_source_label, load_dataset_config, move_target_last, write_dataset,
)


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    cfg = load_dataset_config("business_licenses")
    target = cfg["target"]

    src = os.path.join(cfg["_dir"], cfg["source"]["path"])
    df = pd.read_csv(src)
    print(f"Read {src}: {df.shape}")

    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].str.strip()

    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    if before != len(df):
        print(f"Dropped {before - len(df)} exact duplicate rows; {len(df)} remain")

    print(f"{target} distribution: {df[target].value_counts().to_dict()}")
    df = move_target_last(df, target)

    frames = {}
    sub_n = cfg["outputs"].get("subsample_size")
    if sub_n and sub_n < len(df):
        sub = df.sample(n=sub_n, random_state=cfg["split"].get("random_state", 42)).reset_index(drop=True)
        frames[f"business_licenses_{sub_n // 1000}k.csv"] = add_source_label(sub, target, cfg["split"])
    frames["business_licenses.csv"] = add_source_label(df, target, cfg["split"])

    write_dataset(frames, cfg, cfg["fds"], primary=cfg["outputs"]["primary"])


if __name__ == "__main__":
    main()
