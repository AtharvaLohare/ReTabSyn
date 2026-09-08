"""Prepare the UCI Adult dataset.

Everything generic -- splitting, target placement, FD stats -- lives in
dataset_utils.py. This file holds only what is specific to Adult: fetching the
UCI zip and cleaning its quirks.

Run once on the login node; compute nodes may lack network access.

    python datasets/adult/prepare.py [--columns full]
"""

import argparse
import io
import os
import sys
import zipfile

import pandas as pd
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dataset_utils import (  # noqa: E402
    add_source_label, load_dataset_config, move_target_last, write_dataset,
)

# The 15 columns of UCI Adult, in file order. The raw files have no header row.
ALL_COLUMNS = [
    "age", "workclass", "fnlwgt", "education", "education-num",
    "marital-status", "occupation", "relationship", "race", "sex",
    "capital-gain", "capital-loss", "hours-per-week", "native-country",
    "income",
]


def download(url: str, cache_dir: str) -> pd.DataFrame:
    """Fetch adult.zip and parse adult.data + adult.test into one frame."""
    os.makedirs(cache_dir, exist_ok=True)
    zip_path = os.path.join(cache_dir, "adult.zip")

    if os.path.exists(zip_path):
        print(f"Using cached {zip_path}")
        blob = open(zip_path, "rb").read()
    else:
        print(f"Downloading {url} ...")
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        blob = resp.content
        with open(zip_path, "wb") as f:
            f.write(blob)
        print(f"Cached to {zip_path} ({len(blob)} bytes)")

    frames = []
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        # adult.test has a junk first line: "|1x3 Cross validator"
        for member, skiprows in (("adult.data", 0), ("adult.test", 1)):
            with zf.open(member) as fh:
                df = pd.read_csv(fh, header=None, names=ALL_COLUMNS,
                                 skiprows=skiprows, skipinitialspace=True,
                                 na_values=["?"])
            print(f"  {member}: {len(df)} rows")
            frames.append(df)
    return pd.concat(frames, ignore_index=True)


def clean(df: pd.DataFrame, target: str) -> pd.DataFrame:
    """Strip whitespace, normalise labels, drop missing rows."""
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].str.strip()

    # adult.test writes the label as ">50K." with a trailing period.
    df[target] = df[target].str.rstrip(".")

    before = len(df)
    df = df.dropna().reset_index(drop=True)
    print(f"Dropped {before - len(df)} rows containing '?'; {len(df)} remain")
    return df


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--columns", type=str, default=None,
                   help="'full' for all 15; default is the set in dataset.yaml")
    args = p.parse_args()

    cfg = load_dataset_config("adult")
    target = cfg["target"]

    raw = download(cfg["source"]["url"], os.path.join(cfg["_dir"], "data"))
    df = clean(raw, target)

    columns = ALL_COLUMNS if args.columns == "full" else cfg["columns"]
    df = move_target_last(df[columns], target)
    print(f"Column set ({len(df.columns)}): {list(df.columns)}")

    sub_n = cfg["outputs"]["subsample_size"]
    full = add_source_label(df, target, cfg["split"])
    # The subsample is drawn first, then split, so its own train/test ratio is
    # a clean stratified split rather than whatever the parent split dealt it.
    sub = df.sample(n=min(sub_n, len(df)),
                    random_state=cfg["split"].get("random_state", 42)).reset_index(drop=True)
    sub = add_source_label(sub, target, cfg["split"])

    suffix = f"{len(sub) // 1000}k" if len(sub) % 1000 == 0 else str(len(sub))
    frames = {"adult.csv": full, f"adult_{suffix}.csv": sub}
    write_dataset(frames, cfg, cfg["fds"], primary=cfg["outputs"]["primary"])


if __name__ == "__main__":
    main()
