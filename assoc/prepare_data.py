"""Entry point: prepare one dataset's data (protocol §3, §13 G2).

    python -m assoc.prepare_data --dataset <name> [--seeds 0 1 2]

Writes, under the run folder (protocol §2.2, §3.2):

    clean.csv, test.csv
    s{s}/<name>_n{n}_s{s}.csv        the training rows, with SOURCE_LABEL="train" (S08)
    s{s}/mine_idx.json, val_idx.json row indices into that file (S06)
    manifest.json, DONE

and, for a CONFIRMED card, the committed ``results/ar/<name>/data_manifest.json``.
A DRAFT card may be used only for profiling and smoke tests (§13 G10), so it
requires ``--smoke`` and writes under ``runs/<name>/smoke/`` instead.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import data as data_mod
from .cards import Card, load_card
from .data import DataError, check_expected, clean_frame, pool_and_test, seed_split
from .paths import results_root, runs_root
from .runs import RunRecorder, is_done, seed_all, write_json

DEFAULT_SEEDS = (0, 1, 2)


def data_dir(card: Card, *, smoke: bool) -> Path:
    base = runs_root() / card.name
    return base / "smoke" / "data" if smoke else base / "data"


def prepare(
    card: Card,
    seeds=DEFAULT_SEEDS,
    *,
    smoke: bool = False,
    force: bool = False,
    verify_sha256: bool = True,
    repo=None,
) -> dict:
    """Prepare the data for ``card``. Returns the summary written to the manifest."""
    if not card.is_confirmed and not smoke:
        raise DataError(
            f"card {card.path} has status {card.status}; a DRAFT card is for profiling and "
            f"smoke tests only (§13 G10). Re-run with --smoke, or confirm the card."
        )

    seeds = [int(s) for s in seeds]
    out_dir = data_dir(card, smoke=smoke)
    if is_done(out_dir) and not force:
        print(f"[skip] {out_dir} already has DONE; nothing recomputed (CLAUDE.md).")
        return {"skipped": True, "data_dir": str(out_dir)}

    seeded = seed_all(seeds[0])
    recorder = RunRecorder(
        out_dir,
        card=card,
        config={
            "seeds": seeds,
            "smoke": smoke,
            "card": str(card.path),
            "split": card.split,
            "verify_sha256": verify_sha256,
        },
        seeds={"seed_all": seeded, "data_seeds": seeds, "split_random_state": card.random_state},
        force=True,
    )

    repo_root = Path(repo) if repo is not None else data_mod.REPO
    for entry in card.source_files:
        path = Path(entry["path"])
        recorder.add_input(path if path.is_absolute() else repo_root / path)

    clean, counts = clean_frame(card, repo_root, verify_sha256=verify_sha256)
    pool, test = pool_and_test(clean, card)
    counts["pool_rows"] = int(len(pool))
    counts["test_rows"] = int(len(test))

    problems = check_expected(counts, card)
    if problems:
        raise DataError(
            "the prepared data does not match the card's expected counts:\n  "
            + "\n  ".join(problems)
        )

    clean_path = out_dir / "clean.csv"
    clean.to_csv(clean_path, index=False)
    recorder.add_output(clean_path, rows=len(clean))

    test_path = out_dir / "test.csv"
    test.to_csv(test_path, index=False)
    recorder.add_output(test_path, rows=len(test))

    # The test rows must not move between seeds (protocol §3.3).
    test_index = list(test.index)
    per_seed: dict[str, dict] = {}
    for seed in seeds:
        pool_s, test_s = pool_and_test(clean, card)
        if list(test_s.index) != test_index:
            raise DataError(f"the test split changed at seed {seed}; S04 requires one split for all seeds")
        train, mine_idx, val_idx = seed_split(pool_s, card, seed)

        seed_dir = out_dir / f"s{seed}"
        seed_dir.mkdir(parents=True, exist_ok=True)
        train_out = train.copy()
        train_out["SOURCE_LABEL"] = "train"          # S08; vanilla reads and drops it
        train_path = seed_dir / f"{card.name}_n{card.n_train}_s{seed}.csv"
        train_out.to_csv(train_path, index=False)
        recorder.add_output(train_path, rows=len(train_out))

        mine_path = write_json(seed_dir / "mine_idx.json", mine_idx)
        val_path = write_json(seed_dir / "val_idx.json", val_idx)
        recorder.add_output(mine_path, rows=len(mine_idx))
        recorder.add_output(val_path, rows=len(val_idx))

        per_seed[str(seed)] = {
            "train_rows": int(len(train)),
            "mining_rows": len(mine_idx),
            "validation_rows": len(val_idx),
            "train_file": str(train_path.relative_to(out_dir)),
        }

    summary = {
        "counts": counts,
        "per_seed": per_seed,
        "columns": card.columns,
        "dtypes": {c: str(t) for c, t in clean.dtypes.items()},
        "label": "SMOKE" if smoke else "ACTUAL (data preparation)",
    }
    recorder.note("data", summary)
    manifest_path = recorder.finish()

    if not smoke:
        committed = results_root() / card.name / "data_manifest.json"
        payload = dict(recorder.manifest())
        write_json(committed, payload)
        summary["data_manifest"] = str(committed)

    print(f"[ok] {card.name}: " + ", ".join(f"{k}={v}" for k, v in counts.items() if k != "class_counts"))
    print(f"[ok] manifest: {manifest_path}")
    return summary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Prepare a dataset's data from its card.")
    parser.add_argument("--dataset", required=True, help="dataset name (configs/ar/datasets/<name>.yaml)")
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--smoke", action="store_true", help="allow a DRAFT card; write under runs/<d>/smoke/")
    parser.add_argument("--force", action="store_true", help="recompute even if DONE exists")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        prepare(card, args.seeds, smoke=args.smoke, force=args.force)
    except DataError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
