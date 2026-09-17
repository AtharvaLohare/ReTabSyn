"""Shared helpers for dataset preparation.

Everything a per-dataset prepare.py would otherwise re-implement: baking the
train/test split into the frame, putting the target last, and deriving the FD
mappings and support counts that the evaluation reads back.

A dataset's prepare.py should contain only what is genuinely specific to it --
where the raw data comes from and how it is cleaned.
"""

import json
import os

import numpy as np
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split


def load_dataset_config(dataset: str, root: str = "datasets") -> dict:
    """Read datasets/<dataset>/dataset.yaml, the single source of truth."""
    path = os.path.join(root, dataset, "dataset.yaml")
    with open(path) as f:
        cfg = yaml.safe_load(f)
    cfg.setdefault("name", dataset)
    cfg["_dir"] = os.path.join(root, dataset)
    # split.indices_dir is written relative to the dataset directory, the same
    # as source.path, so resolve it once here rather than in every prepare.py.
    idx_dir = cfg.get("split", {}).get("indices_dir")
    if idx_dir and not os.path.isabs(idx_dir):
        cfg["split"]["indices_dir"] = os.path.join(cfg["_dir"], idx_dir)
    return cfg


def load_split(data_path, split_label=True, random_state=42, num_sample=None):
    """Read a prepared CSV and return (train, test) with SOURCE_LABEL removed.

    Three copies of this logic existed -- pretrain.py, evaluate_fd.py and
    DPOFeatureAndTarget.py -- and they did not agree:

      * pretrain.py did not reset the index; the other two did. Phase 4 aligns
        perturbed pairs against source rows by index, so an unreset index in
        one stage and a reset one in another is a real hazard.
      * the no-SOURCE_LABEL fallback used random_state=42 in pretrain.py but
        42+test_idx in DPOFeatureAndTarget.py, so for any test_idx > 0 the DPO
        stage trained on a DIFFERENT split than pretraining had used. This is
        exactly the fragility that pre-baking SOURCE_LABEL avoids, and it only
        bites when running multiple test indices -- which is what test_idx is
        for.

    The seed is a parameter so existing behavior is preserved rather than
    silently changed; callers that want the divergent seed must ask for it.
    """
    data = pd.read_csv(data_path)
    if num_sample is not None:
        print(f"subsampling!: {num_sample}")
        data = data.sample(num_sample, random_state=42)

    if split_label and "SOURCE_LABEL" in data.columns:
        print("Splitting based on source label!")
        train = data[data["SOURCE_LABEL"] == "train"].drop(columns=["SOURCE_LABEL"])
        test = data[data["SOURCE_LABEL"] == "test"].drop(columns=["SOURCE_LABEL"])
    else:
        print(f"No SOURCE_LABEL; falling back to a random split (random_state={random_state}). "
              f"Both stages must pass the same seed or they will disagree.")
        train, test = train_test_split(data, test_size=0.2, random_state=random_state)

    return train.reset_index(drop=True), test.reset_index(drop=True)


def move_target_last(df: pd.DataFrame, target: str) -> pd.DataFrame:
    """The pipeline reads train.columns[-1] as the target, so it must be last."""
    if target not in df.columns:
        raise KeyError(f"target '{target}' not in columns: {list(df.columns)}")
    cols = [c for c in df.columns if c != target] + [target]
    return df[cols]


def add_source_label(df: pd.DataFrame, target: str, split: dict) -> pd.DataFrame:
    """Bake the train/test split into a SOURCE_LABEL column.

    Pre-baking means every stage reads the same split instead of relying on
    each of them independently passing a matching random_state.

    `split` accepts either test_size (a fraction) or test_num (a row count),
    plus `stratify` (only meaningful for a categorical target). If it names an
    `indices_dir`, the split shipped with the dataset is used verbatim instead
    and every other split key is ignored.
    """
    idx_dir = split.get("indices_dir")
    if idx_dir:
        # The dataset ships its own split. Reproduce it exactly rather than
        # drawing a fresh one: the baselines this data is compared against were
        # trained on THEIR train.csv, so an independent split of the same size
        # puts ~90% of their test rows into our training set. That contaminates
        # every train-on-synthetic/test-on-real number and invalidates DCR
        # outright. Sizes matching is not the same as membership matching.
        tr = np.load(os.path.join(idx_dir, "train_indices.npy"))
        te = np.load(os.path.join(idx_dir, "test_indices.npy"))
        if len(tr) + len(te) != len(df):
            raise ValueError(
                f"shipped split covers {len(tr) + len(te)} rows but the frame "
                f"has {len(df)} -- indices are positional into the full file, "
                f"so they cannot be applied to a subsample or a filtered frame"
            )
        df = df.copy()
        df["SOURCE_LABEL"] = "train"
        df.iloc[te, df.columns.get_loc("SOURCE_LABEL")] = "test"
        return df

    rs = split.get("random_state", 42)
    if "test_num" in split and split["test_num"]:
        test_size = int(split["test_num"])
    else:
        test_size = float(split.get("test_size", 0.2))

    stratify = df[target] if split.get("stratify", False) else None
    train_idx, test_idx = train_test_split(
        df.index, test_size=test_size, random_state=rs, stratify=stratify
    )
    df = df.copy()
    df["SOURCE_LABEL"] = "train"
    df.loc[test_idx, "SOURCE_LABEL"] = "test"
    return df


def build_fd_stats(frames: dict, fds: list, primary: str) -> dict:
    """Derive each FD's value mapping plus per-file training support.

    `frames` maps output filename -> frame. Support is reported per file
    because the frequency-bucketed violation metric must count occurrences in
    the rows the model actually trained on: a value seen twice in a 2k
    subsample but 59 times in the full dataset lands two buckets apart, which
    empties the rare bucket that metric exists to measure.

    Raises if a declared FD does not hold exactly on the primary file -- an
    approximate FD must say so via `confidence` rather than pass silently.
    """
    base = frames[primary]
    stats = {}

    for fd in fds:
        det = list(fd["determinant"])
        dep = fd["dependent"]
        missing = [c for c in det + [dep] if c not in base.columns]
        if missing:
            raise KeyError(f"FD '{fd['id']}' references missing columns: {missing}")

        pairs = base[det + [dep]].drop_duplicates()
        counts = pairs.groupby(det).size()
        ambiguous = counts[counts > 1]
        declared_conf = float(fd.get("confidence", 1.0))
        if len(ambiguous) and declared_conf >= 1.0:
            raise ValueError(
                f"FD '{fd['id']}' is declared exact but {len(ambiguous)} "
                f"determinant value(s) map to more than one {dep}: "
                f"{list(ambiguous.index)[:5]}"
            )

        def _key(row):
            k = tuple(str(row[c]) for c in det)
            return k[0] if len(k) == 1 else " | ".join(k)

        mapping = {}
        for _, row in pairs.iterrows():
            mapping[_key(row)] = row[dep].item() if hasattr(row[dep], "item") else row[dep]

        support = {}
        for name, frame in frames.items():
            tr = frame[frame["SOURCE_LABEL"] == "train"]
            keys = tr[det].astype(str).agg(" | ".join, axis=1) if len(det) > 1 \
                else tr[det[0]].astype(str)
            vc = keys.value_counts().to_dict()
            support[name] = {k: int(vc.get(k, 0)) for k in mapping}

        stats[fd["id"]] = {
            "determinant": det,
            "dependent": dep,
            "mapping": mapping,
            "confidence": declared_conf,
            "n_keys": len(mapping),
            "train_support": support,
        }
    return stats


def write_dataset(frames: dict, cfg: dict, fds: list, primary: str) -> dict:
    """Write every output frame plus fd_stats.json, and report what was written."""
    out_dir = os.path.join(cfg["_dir"], "data")
    os.makedirs(out_dir, exist_ok=True)

    for name, frame in frames.items():
        path = os.path.join(out_dir, name)
        frame.to_csv(path, index=False)
        n_tr = int((frame["SOURCE_LABEL"] == "train").sum())
        n_te = int((frame["SOURCE_LABEL"] == "test").sum())
        print(f"Wrote {path}: {len(frame)} rows ({n_tr} train / {n_te} test)")

    stats = build_fd_stats(frames, fds, primary)
    stats_path = os.path.join(cfg["_dir"], "fd_stats.json")
    with open(stats_path, "w") as f:
        json.dump(stats, f, indent=2)
    print(f"Wrote {stats_path}")
    for fd_id, s in stats.items():
        print(f"  {fd_id}: {s['determinant']} -> {s['dependent']}, {s['n_keys']} keys")
    return stats
