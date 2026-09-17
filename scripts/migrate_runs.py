"""Lift pretrain/ out of the phase folder and name DPO runs by their recipe.

Pretraining happens ONCE per dataset and is reused by every DPO variant, but the
previous layout buried it inside a phase folder:

    runs/<ds>/phase1_baseline/pretrain/   ->  runs/<ds>/pretrain/
    runs/<ds>/phase1_baseline/dpo/        ->  runs/<ds>/<dpo_name>/

so a second DPO experiment would either duplicate a model it never retrained or
reach sideways into the first experiment's folder. After this, each dataset has
one pretrain/ and N sibling DPO directories named for what they actually are.

Moves only -- nothing is deleted, nothing is regenerated, and it is safe to
re-run. The models are the same files on disk at a different path.
"""

import os
import shutil
import sys

RUNS = "runs"
# The Phase 1 DPO recipe: Type I + II + III, 30% Type III share.
DPO_NAME = "dpo_type3_30pct"


def mv(src, dst):
    if not os.path.exists(src) or os.path.exists(dst):
        return 0
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)
    print(f"    {src}  ->  {dst}")
    return 1


def main():
    if not os.path.isdir(RUNS):
        sys.exit(f"no {RUNS}/ here -- run from the repo root")
    moved = 0
    for ds in sorted(os.listdir(RUNS)):
        ds_path = os.path.join(RUNS, ds)
        if not os.path.isdir(ds_path):
            continue
        for run in sorted(os.listdir(ds_path)):
            run_dir = os.path.join(ds_path, run)
            if not os.path.isdir(run_dir) or run in ("pretrain", DPO_NAME):
                continue
            pre, dpo = os.path.join(run_dir, "pretrain"), os.path.join(run_dir, "dpo")
            if not (os.path.isdir(pre) or os.path.isdir(dpo)):
                continue
            print(f"  {run_dir}")
            moved += mv(pre, os.path.join(ds_path, "pretrain"))
            moved += mv(dpo, os.path.join(ds_path, DPO_NAME))
            if os.path.isdir(run_dir) and not os.listdir(run_dir):
                os.rmdir(run_dir)
                print(f"    removed empty {run_dir}")
    print(f"\nmoved {moved} directory pair(s)")


if __name__ == "__main__":
    main()
