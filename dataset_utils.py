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


#: Least share of training rows whose determinant value occurs more than once,
#: for an FD to be measurable. Rows on a once-only key teach the model nothing
#: it can reuse, so a rule below this leaves almost every generated row with a
#: determinant never seen in training and therefore unscoreable.
#:
#: Measured on the rules already run, this separates cleanly where rows-per-key
#: does not (1.51 usable vs 1.05 unusable is too fine a margin to trust):
#:
#:   zip -> council_district    55.0%  ->  47.4% of generated rows scoreable
#:   issue+duration -> expiry   59.0%  ->  62.9%
#:   lat -> lng                  8.4%  ->   0.04%   (8 rows out of 20,000)
MIN_REPEAT_COVERAGE = 0.25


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


def subsample_train(df: pd.DataFrame, n: int, random_state: int = 42) -> pd.DataFrame:
    """Keep every test row; thin the TRAIN rows down to n.

    For a dataset that ships its own split, add_source_label refuses to label a
    subsample at all -- the indices are positional into the full file, so any
    subsample would need a fresh split, and a fresh split puts ~90% of the
    baselines' test rows into our training set. That guard is correct, so the
    only safe way to make such a dataset cheaper to train on is to drop train
    rows AFTER labelling and leave the test side exactly as shipped.

    BRFSS is why this exists: 314,399 train rows means DPO builds 314,399 pairs
    and one arm runs 12-18h against a 24h limit. Thinning the train side to
    50,000 costs ~2h per arm instead, keeps all 34,934 shipped test rows, and
    leaves every FD measurable (wtkg_htm_to_bmi holds 97.6% repeat coverage and
    13.2 rows per key, against the 25% floor above).

    The frame must already carry SOURCE_LABEL.
    """
    if "SOURCE_LABEL" not in df.columns:
        raise KeyError("subsample_train expects a labelled frame; call add_source_label first")
    tr = df[df["SOURCE_LABEL"] == "train"]
    te = df[df["SOURCE_LABEL"] == "test"]
    if n >= len(tr):
        return df
    kept = tr.sample(n=n, random_state=random_state)
    # Original row order, so the file reads like a thinned version of the source
    # rather than a reshuffle of it.
    out = pd.concat([kept, te]).sort_index().reset_index(drop=True)
    print(f"Thinned train {len(tr):,} -> {len(kept):,}; kept all {len(te):,} test rows "
          f"as shipped ({len(out):,} total)")
    return out


def comma_columns(df: pd.DataFrame) -> set:
    """Columns whose values contain a comma.

    GReaT serialises a row as "col is val, col is val, ..." and parses it back
    by splitting on ",". A value that contains one -- university's
    days="F,M,W" -- is therefore indistinguishable from a field boundary and
    parsed back as "F". Handing this set to the sampler lets it tell the two
    apart. Empty for every dataset that has no such value, in which case
    parsing is unchanged.
    """
    return {
        c for c in df.columns
        if df[c].dtype == object and df[c].astype(str).str.contains(",", na=False).any()
    }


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

        # A determinant close to unique cannot be measured. business_licenses
        # declared lat -> lng, lng -> lat and lat -> addressed_license on
        # 17,199 keys over 18,000 training rows, so only 8.4% of rows sat on a
        # key seen more than once. Violation rate then came from 1-9 generated
        # rows out of 20,000 and IPM returned nan in all six runs -- and both
        # reached a results table looking like findings. Refuse the rule here,
        # where a person reads the message.
        train_rows = base[base["SOURCE_LABEL"] == "train"] \
            if "SOURCE_LABEL" in base.columns else base
        det_keys = (train_rows[det[0]].astype(str) if len(det) == 1
                    else train_rows[det].astype(str).agg(" | ".join, axis=1))
        vc = det_keys.value_counts()
        coverage = float(vc[vc >= 2].sum()) / max(len(train_rows), 1)
        if coverage < MIN_REPEAT_COVERAGE and not fd.get("allow_sparse", False):
            raise ValueError(
                f"FD '{fd['id']}' ({'+'.join(det)} -> {dep}): only "
                f"{coverage:.1%} of {len(train_rows):,} training rows sit on a "
                f"determinant value seen more than once ({len(vc):,} distinct "
                f"values). Below {MIN_REPEAT_COVERAGE:.0%} almost every "
                f"generated row carries a determinant never seen in training, "
                f"so the violation denominator collapses and IPM has nothing "
                f"to score. Drop the rule, or set allow_sparse: true to "
                f"declare the limitation deliberately."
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
