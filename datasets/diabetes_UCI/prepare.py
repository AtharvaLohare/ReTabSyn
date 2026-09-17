"""Prepare the diabetes_UCI dataset.

The CSV is supplied rather than downloaded, so it is tracked under source/.
Splitting, target placement and FD stats come from dataset_utils; this file
holds only what is specific to diabetes_UCI.

    python datasets/diabetes_UCI/prepare.py
"""

import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dataset_utils import (  # noqa: E402
    add_source_label, load_dataset_config, move_target_last, write_dataset,
)

NAME = "diabetes_UCI"


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    cfg = load_dataset_config(NAME)
    target = cfg["target"]

    src = os.path.join(cfg["_dir"], cfg["source"]["path"])
    df = pd.read_csv(src)
    print(f"Read {src}: {df.shape}")

    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].str.strip()

    # Duplicates are NOT dropped. Survey and admission records legitimately
    # repeat -- BRFSS has 43,772 identical rows out of 349,341 because many
    # respondents give the same answers across 26 coded questions. Removing
    # them would distort the marginals the fidelity metric compares against.
    print(f"{target} distribution: {df[target].value_counts().to_dict()}")

    df = move_target_last(df, target)
    print(f"Columns ({len(df.columns)}), target last: {list(df.columns)[-3:]}")

    frames = {}
    sub_n = cfg["outputs"].get("subsample_size")
    if sub_n and sub_n < len(df):
        sub = df.sample(n=sub_n, random_state=cfg["split"].get("random_state", 42)).reset_index(drop=True)
        frames[f"{NAME}_{sub_n // 1000}k.csv"] = add_source_label(sub, target, cfg["split"])
    frames[f"{NAME}.csv"] = add_source_label(df, target, cfg["split"])

    write_dataset(frames, cfg, cfg["fds"], primary=cfg["outputs"]["primary"])


if __name__ == "__main__":
    main()
