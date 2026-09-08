"""Prepare the wilt example dataset.

The CSV ships with the repo and needs no cleaning; this only bakes in the
train/test split so wilt reads through the same path as every other dataset
rather than relying on each stage passing a matching random_state.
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
    cfg = load_dataset_config("wilt")
    src = os.path.normpath(os.path.join(cfg["_dir"], cfg["source"]["path"]))
    df = pd.read_csv(src)
    print(f"Read {src}: {df.shape}")
    df = move_target_last(df, cfg["target"])
    frames = {"wilt.csv": add_source_label(df, cfg["target"], cfg["split"])}
    write_dataset(frames, cfg, cfg["fds"], primary=cfg["outputs"]["primary"])


if __name__ == "__main__":
    main()
