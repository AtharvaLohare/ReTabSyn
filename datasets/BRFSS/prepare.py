"""Prepare the BRFSS dataset.

The CSV is supplied rather than downloaded, so it is tracked under source/.
Splitting, target placement and FD stats come from dataset_utils; this file
holds only what is specific to BRFSS.

    python datasets/BRFSS/prepare.py
"""

import argparse
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dataset_utils import (  # noqa: E402
    add_source_label, load_dataset_config, move_target_last, subsample_train,
    write_dataset,
)

NAME = "BRFSS"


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

    labelled = add_source_label(df, target, cfg["split"])

    frames = {}
    # subsample_size would need a fresh split, which add_source_label refuses
    # here because BRFSS ships positional indices -- see subsample_train. Thin
    # the train side instead and keep the shipped test rows.
    sub_n = cfg["outputs"].get("subsample_size")
    if sub_n:
        raise ValueError(
            "BRFSS ships its own split, so outputs.subsample_size cannot be "
            "applied: the indices are positional into the full file. Use "
            "outputs.train_subsample_size, which thins only the train rows."
        )
    train_n = cfg["outputs"].get("train_subsample_size")
    if train_n:
        thinned = subsample_train(labelled, int(train_n),
                                  cfg["split"].get("random_state", 42))
        frames[f"{NAME}_train{int(train_n) // 1000}k.csv"] = thinned
    frames[f"{NAME}.csv"] = labelled

    write_dataset(frames, cfg, cfg["fds"], primary=cfg["outputs"]["primary"])


if __name__ == "__main__":
    main()
