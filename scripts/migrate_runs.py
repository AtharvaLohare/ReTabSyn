"""Move existing runs into the pretrain/ + dpo/ layout.

The original layout grew one directory at a time and ended up asymmetric: the
DPO model lived in the "before" run folder while its metrics lived in a
parallel "<run>_after_dpo" folder, checkpoints carried names like
great gpt2_checkpoint_adult_2k_0 that repeated what the path already said, and
samples sat loose beside metrics.json.

    <run>/checkpoints/greatgpt2_checkpoint_X_0/  ->  <run>/pretrain/model_great/
    <run>/checkpoints/trained_base_gpt2_X_0/     ->  <run>/pretrain/model/
    <run>/trainer/                               ->  <run>/pretrain/trainer/
    <run>/synth_data/X_GReaTgpt2_default_0.csv   ->  <run>/pretrain/sample.csv
    <run>/samples_T*.csv                         ->  <run>/pretrain/samples/T*.csv
    <run>/metrics.json                           ->  <run>/pretrain/metrics.json
    <run>/dpo_model/                             ->  <run>/dpo/model/
    <run>/dpo_synth_data/X_...csv                ->  <run>/dpo/sample.csv
    <run>_after_dpo/samples_T*.csv               ->  <run>/dpo/samples/T*.csv
    <run>_after_dpo/metrics.json                 ->  <run>/dpo/metrics.json

Moves only -- nothing is deleted, and it is safe to re-run.
"""

import os
import shutil
import sys

RUNS = "runs"


def mv(src, dst):
    if not os.path.exists(src) or os.path.exists(dst):
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)
    print(f"    {src}  ->  {dst}")
    return True


def one_dir(path):
    """The single entry in `path`, or None."""
    if not os.path.isdir(path):
        return None
    entries = [e for e in os.listdir(path) if not e.startswith(".")]
    return os.path.join(path, entries[0]) if len(entries) == 1 else None


def migrate(run_dir):
    pre = os.path.join(run_dir, "pretrain")
    dpo = os.path.join(run_dir, "dpo")
    moved = 0

    ck = os.path.join(run_dir, "checkpoints")
    if os.path.isdir(ck):
        for name in os.listdir(ck):
            src = os.path.join(ck, name)
            if name.startswith("trained_base"):
                moved += mv(src, os.path.join(pre, "model"))
            elif name.startswith("great"):
                moved += mv(src, os.path.join(pre, "model_great"))
        if os.path.isdir(ck) and not os.listdir(ck):
            os.rmdir(ck)

    moved += mv(os.path.join(run_dir, "trainer"), os.path.join(pre, "trainer"))

    sd = os.path.join(run_dir, "synth_data")
    csv = one_dir(sd)
    if csv:
        moved += mv(csv, os.path.join(pre, "sample.csv"))
        if os.path.isdir(sd) and not os.listdir(sd):
            os.rmdir(sd)

    for t in ("0.7", "0.8", "1.0"):
        moved += mv(os.path.join(run_dir, f"samples_T{t}.csv"),
                    os.path.join(pre, "samples", f"T{t}.csv"))
    moved += mv(os.path.join(run_dir, "metrics.json"),
                os.path.join(pre, "metrics.json"))

    moved += mv(os.path.join(run_dir, "dpo_model"), os.path.join(dpo, "model"))

    dsd = os.path.join(run_dir, "dpo_synth_data")
    csv = one_dir(dsd)
    if csv:
        moved += mv(csv, os.path.join(dpo, "sample.csv"))
        if os.path.isdir(dsd) and not os.listdir(dsd):
            os.rmdir(dsd)

    after = run_dir + "_after_dpo"
    if os.path.isdir(after):
        for t in ("0.7", "0.8", "1.0"):
            moved += mv(os.path.join(after, f"samples_T{t}.csv"),
                        os.path.join(dpo, "samples", f"T{t}.csv"))
        moved += mv(os.path.join(after, "metrics.json"),
                    os.path.join(dpo, "metrics.json"))
        if not os.listdir(after):
            os.rmdir(after)
            print(f"    removed empty {after}")
    return moved


def main():
    if not os.path.isdir(RUNS):
        sys.exit(f"no {RUNS}/ here -- run from the repo root")
    total = 0
    for ds in sorted(os.listdir(RUNS)):
        ds_path = os.path.join(RUNS, ds)
        if not os.path.isdir(ds_path):
            continue
        for run in sorted(os.listdir(ds_path)):
            if run.endswith("_after_dpo"):
                continue          # handled alongside its base run
            run_dir = os.path.join(ds_path, run)
            if not os.path.isdir(run_dir):
                continue
            print(f"  {run_dir}")
            total += migrate(run_dir)
    print(f"\nmoved {total} item(s)")


if __name__ == "__main__":
    main()
