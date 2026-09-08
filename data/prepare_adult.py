"""Prepare the UCI Adult dataset for FD (functional dependency) experiments.

Writes three artifacts under csv/adult/:

  adult.csv           full cleaned dataset, with a pre-baked SOURCE_LABEL column
  adult_2k.csv        2000-row stratified subsample, same SOURCE_LABEL scheme
  adult_fd_stats.json the education -> education-num mapping plus per-file
                      training-set support for every determinant value

SOURCE_LABEL is baked in so that pretrain.py and DPOFeatureAndTarget.py see the
*same* train/test split without relying on both stages passing a matching
random_state to train_test_split.

Run once on the login node -- compute nodes may not have network access.
"""

import argparse
import io
import json
import os
import zipfile

import pandas as pd
import requests
from sklearn.model_selection import train_test_split

ADULT_URL = "https://archive.ics.uci.edu/static/public/2/adult.zip"

# The 15 columns of UCI Adult, in file order. The raw files have no header row.
ALL_COLUMNS = [
    "age", "workclass", "fnlwgt", "education", "education-num",
    "marital-status", "occupation", "relationship", "race", "sex",
    "capital-gain", "capital-loss", "hours-per-week", "native-country",
    "income",
]

# Default column set: drops fnlwgt (a meaningless high-cardinality survey
# weight) and capital-gain/capital-loss (~92% zeros with a long tail). Shorter
# serialized rows mean shorter GPT-2 sequences, faster training and fewer
# malformed samples. education -> education-num is untouched.
DEFAULT_COLUMNS = [
    "age", "workclass", "education", "education-num", "marital-status",
    "occupation", "relationship", "race", "sex", "hours-per-week",
    "native-country", "income",
]

TARGET = "income"
RANDOM_STATE = 42


def download_adult(cache_dir: str) -> pd.DataFrame:
    """Fetch adult.zip and parse adult.data + adult.test into one frame."""
    os.makedirs(cache_dir, exist_ok=True)
    zip_path = os.path.join(cache_dir, "adult.zip")

    if os.path.exists(zip_path):
        print(f"Using cached {zip_path}")
        blob = open(zip_path, "rb").read()
    else:
        print(f"Downloading {ADULT_URL} ...")
        resp = requests.get(ADULT_URL, timeout=60)
        resp.raise_for_status()
        blob = resp.content
        with open(zip_path, "wb") as f:
            f.write(blob)
        print(f"Cached to {zip_path} ({len(blob)} bytes)")

    frames = []
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        for member, skiprows in (("adult.data", 0), ("adult.test", 1)):
            # adult.test has a junk first line: "|1x3 Cross validator"
            with zf.open(member) as fh:
                df = pd.read_csv(
                    fh,
                    header=None,
                    names=ALL_COLUMNS,
                    skiprows=skiprows,
                    skipinitialspace=True,
                    na_values=["?"],
                )
            print(f"  {member}: {len(df)} rows")
            frames.append(df)

    return pd.concat(frames, ignore_index=True)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace, normalise labels, drop missing rows."""
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].str.strip()

    # adult.test writes the label as ">50K." with a trailing period.
    df[TARGET] = df[TARGET].str.rstrip(".")

    before = len(df)
    df = df.dropna().reset_index(drop=True)
    print(f"Dropped {before - len(df)} rows containing '?'; {len(df)} remain")
    print(f"Label distribution:\n{df[TARGET].value_counts()}")
    return df


def add_source_label(df: pd.DataFrame) -> pd.DataFrame:
    """Stratified 80/20 split baked into a SOURCE_LABEL column."""
    train_idx, test_idx = train_test_split(
        df.index,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=df[TARGET],
    )
    df = df.copy()
    df["SOURCE_LABEL"] = "train"
    df.loc[test_idx, "SOURCE_LABEL"] = "test"
    return df


def select_columns(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    """Keep `columns`, with the target moved last.

    DPOFeatureAndTarget.py treats train.columns[-1] as the target, so income
    must be the final column of the written CSV (SOURCE_LABEL aside, which both
    stages drop before use).
    """
    cols = [c for c in columns if c != TARGET] + [TARGET]
    return df[cols]


def build_fd_stats(frames: dict) -> dict:
    """Derive education -> education-num, plus training support per file.

    `frames` maps output filename -> the frame written to it. Support is
    reported per file because Phase 1's frequency-bucketed violation metric
    must count occurrences in the rows the model actually trained on. Counting
    on full Adult while training on the 2k subsample inflates every count ~22x
    and empties the rare buckets the metric exists to measure.
    """
    full = frames["adult.csv"]

    pairs = full[["education", "education-num"]].drop_duplicates()
    counts = pairs.groupby("education").size()
    ambiguous = counts[counts > 1]
    if len(ambiguous):
        raise ValueError(
            f"education -> education-num is not a function; "
            f"these values map to multiple numbers: {list(ambiguous.index)}"
        )

    mapping = dict(zip(pairs["education"].astype(str),
                       pairs["education-num"].astype(int)))
    mapping = {k: int(v) for k, v in sorted(mapping.items(), key=lambda kv: kv[1])}

    train_support = {}
    for name, df in frames.items():
        train_rows = df[df["SOURCE_LABEL"] == "train"]
        support = train_rows["education"].value_counts().to_dict()
        # Every determinant value gets an entry, including those absent from
        # this file's training split -- a 0 here means "unseen", which Phase 1
        # scores as its own bucket rather than as a violation.
        train_support[name] = {k: int(support.get(k, 0)) for k in mapping}

    return {
        "edu_to_edunum": {
            "determinant": ["education"],
            "dependent": "education-num",
            "mapping": mapping,
            "confidence": 1.0,
            "train_support": train_support,
        }
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--columns", type=str, default="default",
        help="'default' (12 cols, drops fnlwgt/capital-gain/capital-loss), "
             "'full' (all 15), or a comma-separated column list",
    )
    parser.add_argument("--out_dir", type=str, default="csv/adult")
    parser.add_argument("--subsample_size", type=int, default=2000)
    args = parser.parse_args()

    if args.columns == "default":
        columns = DEFAULT_COLUMNS
    elif args.columns == "full":
        columns = ALL_COLUMNS
    else:
        columns = [c.strip() for c in args.columns.split(",")]
        unknown = set(columns) - set(ALL_COLUMNS)
        if unknown:
            raise ValueError(f"Unknown columns: {sorted(unknown)}")

    for required in ("education", "education-num", TARGET):
        if required not in columns:
            raise ValueError(f"Column set must include '{required}'")

    os.makedirs(args.out_dir, exist_ok=True)

    raw = download_adult(args.out_dir)
    df = clean(raw)
    df = select_columns(df, columns)
    print(f"Column set ({len(df.columns)}): {list(df.columns)}")

    full = add_source_label(df)

    # The subsample is drawn first, then split, so its own train/test ratio is
    # a clean stratified 80/20 rather than whatever the parent split happened
    # to deal it.
    sub = df.sample(
        n=min(args.subsample_size, len(df)),
        random_state=RANDOM_STATE,
    ).reset_index(drop=True)
    sub = add_source_label(sub)

    n_sub = len(sub)
    suffix = f"{n_sub // 1000}k" if n_sub % 1000 == 0 else str(n_sub)
    outputs = {"adult.csv": full, f"adult_{suffix}.csv": sub}
    for name, frame in outputs.items():
        path = os.path.join(args.out_dir, name)
        frame.to_csv(path, index=False)
        n_train = (frame["SOURCE_LABEL"] == "train").sum()
        n_test = (frame["SOURCE_LABEL"] == "test").sum()
        print(f"Wrote {path}: {len(frame)} rows ({n_train} train / {n_test} test)")

    stats = build_fd_stats({name: f for name, f in outputs.items()})
    stats_path = os.path.join(args.out_dir, "adult_fd_stats.json")
    with open(stats_path, "w") as f:
        json.dump(stats, f, indent=2)
    print(f"Wrote {stats_path}")
    print(f"  education -> education-num: {len(stats['edu_to_edunum']['mapping'])} values")


if __name__ == "__main__":
    main()
