"""Preflight and plan one batch pipeline run (roadmap B5).

    python -m assoc.plan --dataset <d> --phase 1 --mode check
    python -m assoc.plan --dataset <d> --phase 1 --mode matrix
    python -m assoc.plan --dataset <d> --phase 1 --mode env
    python -m assoc.plan --dataset <d> --seed 0 --mode frame-hash

``slurm/ar/run_phase1.sh`` and ``run_phase2.sh`` hold no knowledge of the
protocol: they ask this module for it. It does four things.

* **Preflight (``check``).** The refusals a pipeline must honour before a GPU
  job starts: the card must be CONFIRMED (§13 G10) and S42's ``max_length`` must
  fit GPT-2's context (S46, §13 G7). With ``--smoke`` the first becomes a
  warning, because a smoke test proves the pipeline and is never a result; S46
  stays a refusal, since the sampler cannot run past it either. **Gate verdicts
  are notes, never refusals** (the user, 2026-10-28): a Gate 1 count below S29's
  threshold, and for Phase 2 any Gate 2 verdict other than GO, are printed as
  "GATE NOTE" warnings and reported beside the results; the run goes ahead.
* **Time limits (``env``).** One ``--time`` per job type, scaled by the
  dataset's serialized row length, printed as shell variables.
* **The matrix (``matrix``).** Every command of the protocol §8.2 / §10.9 run
  matrix, including the §5.3 vanilla command lines with their §5.2 flags. This
  is what ``--dry-run`` prints.
* **The augmented-frame hash (``frame-hash``).** What a training run recorded
  for one seed (§6 step 1), so every sampling job can be told to rebuild
  exactly that frame.

Nothing here is dataset-specific (§13 G1): every value comes from the card, the
configs and the committed rule sets.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import shlex
import sys
from pathlib import Path

from .augment import (
    DYNAMIC_N_AUG,
    GPT2_CONTEXT,
    augmented_frame,
    n_aug_for,
    token_report,
    vanilla_training_frame,
)
from .cards import Card, load_card, sha256_file
from .config import load_phase2_config
from .gate2 import VERDICT_GO
from .paths import REPO, results_root, runs_root
from .runs import write_json
from .sample import DEFAULT_ROWS
from .train import A_BATCH_SIZE, A_EPOCHS, B_BATCH_SIZE, B_EPOCHS, B_LEARNING_RATE, a_model_folders
from .vanilla import (
    D1,
    D2,
    D3,
    POOL,
    SETTINGS,
    STAGE_A,
    STAGE_B,
    STAGE_C,
    dpo_command,
    model_dir_for,
    phase2_dir,
    phase2_table_dir,
    pretrain_command,
    samples_dir,
    stage_dir,
    training_csv,
)

# ---------------------------------------------------------------- time limits
#
# Base minutes per job type, at the reference row length below, with the margin
# already in them. They are estimates, not measurements: the only GPU work so
# far is the tiny environment check and the B3/B4 checks (`status.md` §2.8,
# §2.9), which time model loading and generation but not a full 50-epoch run.
# Every job logs its own wall time and every manifest records `duration_s`, so
# these can be tightened after the first real run (roadmap B5, Prompt 8).
#
# How they were derived, for the reference length:
#   * A (S32): 50 epochs x ceil(6,000/64) = 4,700 optimiser steps of GPT-2 at
#     batch 64, plus SMOTE, tokenization and the two model saves.
#   * B (S34): 3 epochs over the Type I/II pairs built from the same 6,000
#     rows, at four forward passes per pair (policy and reference, chosen and
#     rejected), plus pair building.
#   * A sampling job: 10,000 parsed rows (S44) at 100 sequences per generate
#     call (S43), with room for a high parse-failure rate; the pool is 30,000
#     rows (§10.2), so three times that.
#   * The CPU jobs: the six utility models and the DCR matrix per table (§7.3,
#     §7.4). The two evaluators re-score every table in their own process, so
#     they get the sum of those.
#   * tune: six grid points (S74), each a short training run plus a fresh
#     10,000-row sample (§10.7 step 2).
REFERENCE_ROW_TOKENS = 150        # the serialized row length the estimates assume
TIME_ROUND_MINUTES = 5

JOB_MINUTES: dict[str, dict] = {
    #                     gpu     full  smoke  scaled by row length
    "prepare":  {"gpu": False, "base": 120, "smoke": 45, "scale": False},
    "train_A":  {"gpu": True,  "base": 150, "smoke": 30, "scale": True},
    "train_B":  {"gpu": True,  "base": 120, "smoke": 30, "scale": True},
    "sample":   {"gpu": True,  "base": 120, "smoke": 30, "scale": True},
    # Measured in the B5 smoke: one score job took 34 min on 200-row tables,
    # where the floor's own 1,000 rows and the 9,045-row test split dominate,
    # and Gate 2 re-scores every table of every seed in one process. The real
    # 10,000-row tables are slower, and these are CPU jobs, so the limits are
    # generous on purpose.
    "score":    {"gpu": False, "base": 300, "smoke": 90, "scale": False},
    "gate2":    {"gpu": False, "base": 600, "smoke": 120, "scale": False},
    "pool":     {"gpu": True,  "base": 300, "smoke": 30, "scale": True},
    "lever":    {"gpu": False, "base": 180, "smoke": 45, "scale": False},
    "d123":     {"gpu": False, "base": 180, "smoke": 45, "scale": False},
    "tune":     {"gpu": True,  "base": 360, "smoke": 90, "scale": True},
    "train_C":  {"gpu": True,  "base": 120, "smoke": 30, "scale": True},
    "gonogo":   {"gpu": False, "base": 600, "smoke": 120, "scale": False},
}

PHASE1_JOBS = ("prepare", "train_A", "train_B", "sample", "score", "gate2")
PHASE2_JOBS = ("pool", "lever", "d123", "tune", "train_C", "sample", "score", "gonogo")
POSTHOC_TABLES = (D1, D2, D3)     # §10.3-§10.5; C is sampled, not filtered

DEFAULT_SEEDS = (0, 1, 2)
SMOKE_SAMPLE_ROWS = 200           # §8.1 step 2: tiny sizes, never a result
# A at 1 epoch has not learned the row format at all (parse-failure rate 0.998
# measured in §2.10), which leaves every later smoke check with an empty table
# and Phase 2 with an empty pool. A few epochs are still a shrink of S32's 50
# and make the chain's later steps mean something. B stays at 1 epoch: it
# inherits A's model, and one DPO epoch is enough to prove the plumbing.
SMOKE_EPOCHS = 15                 # A (S32 is 50)
SMOKE_EPOCHS_B = 1                # B (S34 is 3)
SMOKE_MAX_BATCHES = 20            # a 1-epoch model may never parse a row (§2.8)
SMOKE_PHASE2_CONFIG = "configs/ar/phase2_smoke.yaml"   # the same method, smaller sizes
# C refuses to train without a grid point, and a smoke tuning run writes no
# selection file (§10.7 writes one only for a real run), so the smoke passes a
# point explicitly. It is a size, not a tuning result: the real C always takes
# the seed-0 selection.
SMOKE_C_POINT = {"learning_rate": 1e-5, "epochs": 1, "batch_size": 16}


class PlanError(RuntimeError):
    """The pipeline must refuse to run."""


# ------------------------------------------------------------------- helpers
def rules_folder(card: Card, seed: int, *, smoke: bool = False) -> Path:
    """Where this seed's rule set lives, without loading it (§4.6)."""
    if smoke:
        return runs_root() / card.name / "smoke" / "rules" / f"s{int(seed)}"
    return results_root() / card.name / "rules" / f"s{int(seed)}"


def _rules_summary(card: Card, seed: int, *, smoke: bool = False) -> dict | None:
    """One seed's rule summary, or ``None`` when it has not been mined."""
    path = rules_folder(card, seed, smoke=smoke) / "summary.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def gate1_status(card: Card, seeds, *, smoke: bool = False) -> dict:
    """Gate 1 per seed, read from the committed summaries (S29, §4.7)."""
    out: dict[str, dict] = {}
    for seed in seeds:
        summary = _rules_summary(card, seed, smoke=smoke)
        if summary is None:
            out[str(seed)] = {"state": "not mined", "count": None, "passes": None}
            continue
        gate1 = summary.get("gate1") or {}
        out[str(seed)] = {
            "state": "recorded",
            "count": gate1.get("count"),
            "min_rules": gate1.get("min_rules"),
            "passes": bool(gate1.get("passes")),
        }
    return out


CONTEXT_CACHE = "context_check.json"


def context_check(card: Card, seeds, *, smoke: bool = False, use_cache: bool = True) -> dict:
    """S46 / §13 G7: S42's ``max_length`` for every seed, from the augmented frame.

    Rebuilding the SMOTE-augmented frame and tokenizing it takes about ten
    seconds per seed, and the pipelines ask for this on every submission, so the
    answer is cached next to the training rows under the sha256 of that file. A
    changed file (or ``use_cache=False``) measures it again.
    """
    out: dict[str, dict] = {}
    for seed in seeds:
        path = training_csv(card, seed, smoke=smoke)
        if not path.exists():
            out[str(seed)] = {"state": "no data", "max_length": None, "fits": None}
            continue
        digest = sha256_file(path)
        cache = path.parent / CONTEXT_CACHE
        if use_cache and cache.exists():
            try:
                payload = json.loads(cache.read_text())
            except ValueError:
                payload = {}
            # The frame depends on the card's split.n_aug too; a cache from before
            # that field existed was measured with vanilla's dynamic count.
            if (payload.get("csv_sha256") == digest and payload.get("entry")
                    and payload.get("card_n_aug", DYNAMIC_N_AUG) == card.n_aug):
                out[str(seed)] = dict(payload["entry"], state="cached")
                continue
        train = vanilla_training_frame(path)
        aug, _ = augmented_frame(train, int(seed), card.n_aug)
        report = token_report(aug)
        entry = {
            "state": "measured",
            "rows": int(len(aug)),
            "n_aug": int(n_aug_for(len(train), card.n_aug)),
            "longest_row_tokens": int(report["longest_row_tokens"]),
            "max_length": int(report["max_length"]),
            "context": int(GPT2_CONTEXT),
            "fits": bool(report["fits_context"]),
        }
        out[str(seed)] = entry
        write_json(cache, {"csv": str(path), "csv_sha256": digest, "card_n_aug": card.n_aug,
                           "entry": entry})
    return out


def profile_max_length(card: Card) -> int | None:
    """The S42 ``max_length`` the profiler recorded (§13 G5), used for the time limits."""
    path = results_root() / card.name / "profile.json"
    if not path.exists():
        return None
    tokens = ((json.loads(path.read_text()).get("part_b") or {}).get("tokens") or {})
    value = tokens.get("max_length")
    return None if value is None else int(value)


def row_length(card: Card, seeds=(0,), *, smoke: bool = False) -> tuple[int, str]:
    """``(max_length, where it came from)``: the measured value, else the profiler's."""
    measured = [
        entry["max_length"] for entry in context_check(card, seeds, smoke=smoke).values()
        if entry.get("max_length")
    ]
    if measured:
        return max(measured), "measured from the augmented frame"
    from_profile = profile_max_length(card)
    if from_profile:
        return from_profile, "the committed profile"
    return REFERENCE_ROW_TOKENS, "the reference length (nothing measured yet)"


def token_scale(max_length: int) -> float:
    """How much longer this dataset's rows are than the reference length."""
    return max(1.0, float(max_length) / float(REFERENCE_ROW_TOKENS))


def time_limit(job: str, *, scale: float = 1.0, smoke: bool = False) -> str:
    """``--time`` for one job type, as ``HH:MM:SS``."""
    spec = JOB_MINUTES[job]
    minutes = float(spec["smoke" if smoke else "base"])
    if spec["scale"]:
        minutes *= scale
    minutes = int(math.ceil(minutes / TIME_ROUND_MINUTES) * TIME_ROUND_MINUTES)
    return f"{minutes // 60:02d}:{minutes % 60:02d}:00"


def time_limits(card: Card, seeds=(0,), *, smoke: bool = False) -> dict:
    """Every job type's ``--time``, plus the row length they were scaled by."""
    max_length, source = row_length(card, seeds, smoke=smoke)
    scale = token_scale(max_length)
    return {
        "max_length": max_length,
        "max_length_source": source,
        "reference_row_tokens": REFERENCE_ROW_TOKENS,
        "scale": round(scale, 3),
        "limits": {job: time_limit(job, scale=scale, smoke=smoke) for job in JOB_MINUTES},
    }


def gate2_verdict(card: Card) -> dict:
    """That dataset's recorded Gate 2 verdict (§9), or a note that there is none."""
    path = results_root() / card.name / "gate2.json"
    if not path.exists():
        return {"state": "missing", "path": str(path), "verdict": None, "is_go": False}
    payload = json.loads(path.read_text())
    verdict = payload.get("verdict")
    return {
        "state": "recorded",
        "path": str(path),
        "verdict": verdict,
        "is_go": verdict == VERDICT_GO,
        "report": payload.get("report"),
    }


def frame_hash(card: Card, seed: int, *, smoke: bool = False) -> str | None:
    """The augmented-frame hash a training run recorded for this seed (§6 step 1)."""
    for stage in (STAGE_A, STAGE_B):
        manifest = stage_dir(card, seed, stage, smoke=smoke) / "manifest.json"
        if not manifest.exists():
            continue
        value = (json.loads(manifest.read_text()).get("augmented_frame") or {}).get("sha256")
        if value:
            return str(value)
    return None


# ----------------------------------------------------------------- preflight
def preflight(card: Card, seeds, *, phase: int, smoke: bool = False,
              require_rules: bool = False, exploratory: bool = False) -> dict:
    """Every refusal and warning for one pipeline run."""
    seeds = [int(s) for s in seeds]
    refusals: list[str] = []
    warnings: list[str] = []

    status_problem = (
        f"card {card.path} has status {card.status}; a card must be CONFIRMED before its "
        f"dataset is run (§13 G10)"
    )
    if not card.is_confirmed:
        (warnings if smoke else refusals).append(status_problem)

    gate1 = gate1_status(card, seeds, smoke=smoke)
    for seed in seeds:
        entry = gate1[str(seed)]
        if entry["state"] != "recorded":
            message = (
                f"seed {seed}: no rule set on disk yet, so Gate 1 is unknown "
                f"(`python -m assoc.mine_rules --dataset {card.name}` writes it)"
            )
            (refusals if require_rules and not smoke else warnings).append(message)
        elif not entry["passes"]:
            # Gates are checks, not deciders (the user, 2026-10-28): the verdict is
            # reported beside the results and never stops a run. The threshold is
            # still never changed for a dataset.
            warnings.append(
                f"GATE NOTE: seed {seed}: Gate 1 count {entry['count']} is below "
                f"{entry['min_rules']} (S29). Noted, not blocking"
            )

    context = context_check(card, seeds, smoke=smoke)
    for seed in seeds:
        entry = context[str(seed)]
        if entry.get("max_length") is None:
            warnings.append(
                f"seed {seed}: no prepared training rows yet, so the S46 context check is "
                f"deferred to the data job, which re-runs it"
            )
        elif not entry["fits"]:
            refusals.append(
                f"seed {seed}: S42 max_length {entry['max_length']} exceeds GPT-2's "
                f"{entry['context']}-token context (S46, §13 G7). Stop and ask before any GPU job"
            )

    gate2 = gate2_verdict(card) if phase == 2 else None
    if phase == 2 and not gate2["is_go"]:
        # Gates are checks, not deciders (the user, 2026-10-28): Phase 2 runs
        # whatever Gate 2 says, and its verdict is named here and reported beside
        # the results. The verdict itself is never edited. (`exploratory`, the
        # 2026-10-26 opt-in for exactly this, is now the default and has no effect.)
        warnings.append(
            f"GATE NOTE: Gate 2 is {gate2['verdict'] or 'not recorded'} ({gate2['path']}). "
            f"Noted, not blocking"
        )

    return {
        "dataset": card.name,
        "card_status": card.status,
        "card_sha256": card.sha256,
        "phase": int(phase),
        "seeds": seeds,
        "smoke": bool(smoke),
        "gate1": gate1,
        "context": context,
        "gate2": gate2,
        "time": time_limits(card, seeds, smoke=smoke),
        "refusals": refusals,
        "warnings": warnings,
        "ok": not refusals,
    }


def print_check(result: dict) -> None:
    card_line = (
        f"dataset {result['dataset']}: card {result['card_status']}, "
        f"phase {result['phase']}, seeds {result['seeds']}"
        + (", SMOKE" if result["smoke"] else "")
    )
    print(card_line)
    for seed in result["seeds"]:
        gate1 = result["gate1"][str(seed)]
        context = result["context"][str(seed)]
        print(
            f"  seed {seed}: Gate 1 {gate1['state']}"
            + (f" count {gate1['count']} "
               f"({'PASS' if gate1['passes'] else 'FAIL'})" if gate1["state"] == "recorded" else "")
            + f"; S42 max_length "
            + (f"{context['max_length']} (fits: {context['fits']}, {context['state']})"
               if context.get("max_length") is not None else context["state"])
        )
    if result["gate2"] is not None:
        print(f"  Gate 2: {result['gate2']['verdict'] or 'not evaluated'}")
    time = result["time"]
    print(
        f"  row length {time['max_length']} tokens ({time['max_length_source']}), "
        f"time scale x{time['scale']}"
    )
    for job, limit in time["limits"].items():
        print(f"    --time {limit}  {job}")
    for warning in result["warnings"]:
        print(f"  [warn] {warning}")
    for refusal in result["refusals"]:
        print(f"  [refuse] {refusal}", file=sys.stderr)


def _shell(name: str, value) -> str:
    """One ``NAME='value'`` line, safe to ``eval`` in bash."""
    text = "" if value is None else str(value)
    return f"{name}='" + text.replace("'", "'\\''") + "'"


def pipeline_env(card: Card, seeds, *, phase: int, smoke: bool = False) -> dict:
    """Every size and path a pipeline script needs, in one place (§13 G1).

    The sizes live here, not in the shell scripts: the protocol's values (S44,
    §10.2, §10.9) and the smoke's tiny ones are then written once.
    """
    seeds = [int(s) for s in seeds]
    config = REPO / SMOKE_PHASE2_CONFIG if smoke else None
    phase2 = load_phase2_config(config)
    env = {
        "AR_DATASET": card.name,
        "AR_CARD_STATUS": card.status,
        "AR_SEEDS": " ".join(str(s) for s in seeds),
        "AR_SEEDS_CSV": ",".join(str(s) for s in seeds),
        "AR_SMOKE_MODE": "1" if smoke else "",
        "AR_SMOKE_FLAG": "--smoke" if smoke else "",
        "AR_SAMPLE_ROWS": SMOKE_SAMPLE_ROWS if smoke else DEFAULT_ROWS,
        "AR_POOL_ROWS": int(phase2["pool"]["rows"]),
        "AR_TABLE_ROWS": int(phase2["baselines"]["rows"]),
        "AR_TUNING_SEED": int(phase2["tuning"]["seed"]),
        "AR_PHASE2_CONFIG": REPO / SMOKE_PHASE2_CONFIG if smoke else "",
        "AR_TRAIN_EPOCHS": SMOKE_EPOCHS if smoke else "",
        "AR_TRAIN_EPOCHS_B": SMOKE_EPOCHS_B if smoke else "",
        "AR_MAX_BATCHES": SMOKE_MAX_BATCHES if smoke else "",
        "AR_SMOKE_DOCS": smoke_docs_dir(card) if smoke else "",
        "AR_SMOKE_RESULTS": smoke_results_dir(card) if smoke else "",
        # A smoke tuning run writes its grid table beside the run, not into
        # results/ar/<d>/phase2/ (§10.7 commits a selection only for a real
        # run), so the pipeline needs that path for the ar_run tolerance.
        "AR_SMOKE_TUNING_JSON": (
            phase2_dir(card, int(phase2["tuning"]["seed"]), smoke=True) / "tuning" / "tuning.json"
            if smoke else ""
        ),
        "AR_C_POINT": (
            f"--learning-rate {SMOKE_C_POINT['learning_rate']:g} "
            f"--epochs {SMOKE_C_POINT['epochs']:g} "
            f"--batch-size {SMOKE_C_POINT['batch_size']}" if smoke else ""
        ),
    }
    result = preflight(card, seeds, phase=phase, smoke=smoke)
    env["AR_PLAN_OK"] = "1" if result["ok"] else "0"
    env["AR_MAX_LENGTH"] = result["time"]["max_length"]
    env["AR_TIME_SCALE"] = result["time"]["scale"]
    for job, limit in result["time"]["limits"].items():
        env[f"AR_TIME_{job.upper()}"] = limit
    return env


def smoke_docs_dir(card: Card) -> Path:
    """Where a smoke run writes ``gate2.md`` / ``phase2.md``: never ``docs/ar/<d>/``."""
    return runs_root() / card.name / "smoke" / "docs"


def smoke_results_dir(card: Card) -> Path:
    """Where a smoke run writes its verdict JSON: never ``results/ar/<d>/``."""
    return runs_root() / card.name / "smoke" / "results"


def job_paths(card: Card, seed: int, *, smoke: bool = False) -> dict:
    """The run-layout paths one job needs for one seed (§2.2)."""
    seed = int(seed)
    paths = {
        "AR_SEED": seed,
        "AR_TRAIN_CSV": training_csv(card, seed, smoke=smoke),
        "AR_A_DIR": stage_dir(card, seed, STAGE_A, smoke=smoke),
        "AR_B_MODEL": model_dir_for(card, seed, STAGE_B, smoke=smoke),
        "AR_C_MODEL": model_dir_for(card, seed, STAGE_C, smoke=smoke),
        "AR_POOL_DIR": phase2_table_dir(card, seed, POOL, smoke=smoke),
        "AR_FRAME_HASH": frame_hash(card, seed, smoke=smoke) or "",
    }
    for table in POSTHOC_TABLES:
        paths[f"AR_{table}_TABLE"] = phase2_table_dir(card, seed, table, smoke=smoke) / "samples.csv"
    return paths


JOB_FOLDERS = ("A", "B", "C", "pool", "sample")


def job_folder(card: Card, seed: int, job: str, *, stage: str | None = None,
               setting: str | None = None, smoke: bool = False) -> Path:
    """The run folder one GPU job writes, so the job script can see its DONE.

    The job scripts check the GPU before Python runs, and a device another user
    is holding makes them exit 75. A step that already has DONE recomputes
    nothing (CLAUDE.md), so it must not ask for a GPU at all -- job 42926
    failed exactly that way on 2026-10-25.
    """
    seed = int(seed)
    if job == "A":
        return stage_dir(card, seed, STAGE_A, smoke=smoke)
    if job == "B":
        return stage_dir(card, seed, STAGE_B, smoke=smoke)
    if job == "C":
        # --stage names a C variant (C_<name>), which has its own folder.
        return phase2_table_dir(card, seed, stage or STAGE_C, smoke=smoke)
    if job == "pool":
        return phase2_table_dir(card, seed, POOL, smoke=smoke)
    if job == "sample":
        if not stage or not setting:
            raise PlanError("a sample job needs --stage and --setting")
        return samples_dir(card, seed, stage, setting, smoke=smoke)
    raise PlanError(f"unknown job {job!r}; expected one of {', '.join(JOB_FOLDERS)}")


def print_shell(values: dict) -> None:
    """Shell variables for the pipeline scripts to ``eval``."""
    for name, value in values.items():
        print(_shell(name, value))


# -------------------------------------------------------------- the matrix
def _py(module: str, *args: str) -> str:
    return " ".join(["python", "-m", module, *args])


def _seed_args(seeds) -> str:
    return " ".join(str(int(s)) for s in seeds)


def phase1_matrix(card: Card, seeds, *, smoke: bool = False) -> list[str]:
    """Protocol §8.2's matrix for one dataset, as the commands the jobs run."""
    seeds = [int(s) for s in seeds]
    smoke_flag = " --smoke" if smoke else ""
    rows = int(SMOKE_SAMPLE_ROWS if smoke else DEFAULT_ROWS)
    epochs = SMOKE_EPOCHS
    lines = [
        f"# Phase 1 for {card.name}: seeds {seeds}, "
        f"{2 * len(SETTINGS) * len(seeds)} evaluation tables (protocol §8.2)"
        + ("  [SMOKE: tiny sizes, never a result]" if smoke else ""),
        "",
        "## 1. data and rules (CPU)",
        "    " + _py("assoc.prepare_data", "--dataset", card.name, "--seeds", _seed_args(seeds))
        + smoke_flag,
        "    " + _py("assoc.mine_rules", "--dataset", card.name, "--seeds", _seed_args(seeds))
        + smoke_flag,
        "    " + _py("assoc.plan", "--dataset", card.name, "--phase", "1",
                     "--seeds", _seed_args(seeds), "--mode", "check", "--require-rules")
        + smoke_flag,
        "",
    ]

    for stage, letter in ((STAGE_A, "2"), (STAGE_B, "3")):
        lines.append(f"## {letter}. train {stage} (1 GPU per seed, array over seeds)")
        for seed in seeds:
            extra = f" --epochs {epochs}" if smoke else ""
            lines.append(
                "    " + _py("assoc.train", "--dataset", card.name, "--seed", str(seed),
                             "--stage", stage) + extra + smoke_flag
            )
            data_path = training_csv(card, seed, smoke=smoke)
            if stage == STAGE_A:
                command = pretrain_command(
                    card, seed,
                    data_path=data_path,
                    checkpoint_dir=stage_dir(card, seed, STAGE_A, smoke=smoke),
                    epochs=epochs if smoke else A_EPOCHS,
                    batch_size=A_BATCH_SIZE,
                    n_aug=card.n_aug,
                    python="python",
                )
            else:
                checkpoint, base = a_model_folders(card, seed, smoke=smoke)
                run_dir = stage_dir(card, seed, STAGE_B, smoke=smoke)
                command = dpo_command(
                    card, seed,
                    data_path=data_path,
                    checkpoint_path=checkpoint, base_model_path=base,
                    output_dir=run_dir / "model", synth_data_dir=run_dir / "synth",
                    epochs=epochs if smoke else B_EPOCHS,
                    batch_size=B_BATCH_SIZE, learning_rate=B_LEARNING_RATE,
                    n_aug=card.n_aug, python="python",
                )
            lines.append("      §5.3: " + shlex.join(command))
        lines.append("")

    lines.append(f"## 4. sampling: {{{STAGE_A}, {STAGE_B}}} x {{{', '.join(SETTINGS)}}}, "
                 f"{rows} rows each (1 GPU per task)")
    for seed in seeds:
        for stage in (STAGE_A, STAGE_B):
            for setting in SETTINGS:
                extra = (f" --max-batches {SMOKE_MAX_BATCHES} --allow-short" if smoke else "")
                lines.append(
                    "    " + _py("assoc.sample", "--dataset", card.name, "--seed", str(seed),
                                 "--stage", stage, "--setting", setting, "--n", str(rows))
                    + " --expect-frame-hash <the hash A recorded>" + extra + smoke_flag
                )
    lines.append("")

    lines.append("## 5. scoring (CPU, per seed: the floor and the four tables)")
    for seed in seeds:
        lines.append(
            "    " + _py("assoc.score", "--dataset", card.name, "--seed", str(seed), "--floor")
            + smoke_flag
        )
        for stage in (STAGE_A, STAGE_B):
            for setting in SETTINGS:
                lines.append(
                    "    " + _py("assoc.score", "--dataset", card.name, "--seed", str(seed),
                                 "--stage", stage, "--setting", setting) + smoke_flag
                )
    lines += [
        "",
        "## 6. Gate 2 (CPU; it re-scores every table in its own process)",
        "    " + _py("assoc.gate2", "--dataset", card.name, "--seeds", _seed_args(seeds))
        + smoke_flag,
        "",
        f"## optional, not submitted: B_lib and its model-setting sample (S38, seed {seeds[0]})",
        "    " + _py("assoc.train", "--dataset", card.name, "--seed", str(seeds[0]),
                     "--stage", "Blib"),
        "    " + _py("assoc.sample", "--dataset", card.name, "--seed", str(seeds[0]),
                     "--stage", "Blib", "--setting", "model", "--n", str(DEFAULT_ROWS)),
        "",
    ]
    return lines


def phase2_matrix(card: Card, seeds, *, smoke: bool = False) -> list[str]:
    """Protocol §10.9's matrix for one dataset, as the commands the jobs run."""
    seeds = [int(s) for s in seeds]
    phase2 = load_phase2_config(
        REPO / SMOKE_PHASE2_CONFIG if smoke else None
    )
    smoke_flag = " --smoke" if smoke else ""
    config_flag = f" --config {SMOKE_PHASE2_CONFIG}" if smoke else ""
    pool_rows = int(phase2["pool"]["rows"])
    table_rows = int(phase2["baselines"]["rows"])
    sample_rows = int(SMOKE_SAMPLE_ROWS if smoke else DEFAULT_ROWS)
    tuning_seed = int(phase2["tuning"]["seed"])
    short = f" --max-batches {SMOKE_MAX_BATCHES} --allow-short" if smoke else ""
    grid = phase2["tuning"]["grid"]
    points = len(grid["learning_rate"]) * len(grid["epochs"]) * len(grid["batch_size"])

    lines = [
        f"# Phase 2 for {card.name}: seeds {seeds} (protocol §10.9; no E, S77)"
        + ("  [SMOKE: tiny sizes, never a result]" if smoke else ""),
        "",
        f"## 1. pools: {pool_rows} rows from {STAGE_B} in the model setting (1 GPU per seed)",
    ]
    for seed in seeds:
        lines.append(
            "    " + _py("assoc.sample", "--dataset", card.name, "--seed", str(seed),
                         "--stage", POOL, "--setting", "model", "--n", str(pool_rows),
                         "--model-dir", str(stage_dir(card, seed, STAGE_B, smoke=smoke) / "model"),
                         "--out", str(phase2_table_dir(card, seed, POOL, smoke=smoke)))
            + short + smoke_flag
        )
    lines += [
        "",
        "## 2. lever check (CPU; the chain stops here if it escalates, §10.1 step 3)",
        "    " + _py("assoc.lever_check", "--dataset", card.name, "--seeds", _seed_args(seeds))
        + config_flag + smoke_flag,
        "",
        f"## 3. D1, D2, D3: {table_rows} rows each (CPU, §10.3-§10.5)",
        "    " + _py("assoc.posthoc", "--dataset", card.name, "--seed", _seed_args(seeds),
                     "--commit") + config_flag + smoke_flag,
        "",
        f"## 4. tuning grid on seed {tuning_seed}: {points} points (1 GPU, §10.7)",
        "    " + _py("assoc.tune", "--dataset", card.name, "--seed", str(tuning_seed))
        + config_flag + short + smoke_flag,
        "",
        "## 5. C, with the selected grid point (1 GPU per seed, §10.6)",
    ]
    for seed in seeds:
        selected = (
            " --learning-rate <smoke value> --epochs 1 --batch-size 16" if smoke
            else "  (the grid point comes from the seed-"
                 f"{tuning_seed} tuning selection)"
        )
        lines.append(
            "    " + _py("assoc.calibrate", "--dataset", card.name, "--seed", str(seed))
            + config_flag + smoke_flag + selected
        )
    lines += ["", f"## 6. C samples: both settings, {sample_rows} rows each (1 GPU per task)"]
    for seed in seeds:
        for setting in SETTINGS:
            lines.append(
                "    " + _py("assoc.sample", "--dataset", card.name, "--seed", str(seed),
                             "--stage", STAGE_C, "--setting", setting, "--n", str(sample_rows))
                + short + smoke_flag
            )
    lines += ["", "## 7. scoring (CPU, per seed: D1, D2, D3 and C in both settings)"]
    for seed in seeds:
        for table in ("D1", "D2", "D3"):
            lines.append(
                "    " + _py("assoc.score", "--dataset", card.name, "--seed", str(seed),
                             "--table", str(phase2_table_dir(card, seed, table, smoke=smoke)
                                            / "samples.csv"),
                             "--label", table) + smoke_flag
            )
        for setting in SETTINGS:
            lines.append(
                "    " + _py("assoc.score", "--dataset", card.name, "--seed", str(seed),
                             "--stage", STAGE_C, "--setting", setting) + smoke_flag
            )
    lines += [
        "",
        "## 8. go / no-go (CPU; it re-scores every table in its own process, §11)",
        "    " + _py("assoc.gonogo", "--dataset", card.name, "--seeds", _seed_args(seeds))
        + smoke_flag,
        "",
    ]
    return lines


def matrix(card: Card, seeds, *, phase: int, smoke: bool = False) -> list[str]:
    return (phase1_matrix if int(phase) == 1 else phase2_matrix)(card, seeds, smoke=smoke)


# ---------------------------------------------------------------- entry point
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Preflight and plan a batch pipeline run.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--seed", type=int, default=None, help="one seed (frame-hash mode)")
    parser.add_argument("--phase", type=int, default=1, choices=[1, 2])
    parser.add_argument("--mode", default="check",
                        choices=["check", "env", "paths", "matrix", "frame-hash", "json",
                                 "done"])
    parser.add_argument("--job", default=None, choices=list(JOB_FOLDERS),
                        help="done mode: which job's folder to look at")
    parser.add_argument("--stage", default=None, help="done mode, sample jobs: A, B or C")
    parser.add_argument("--setting", default=None, help="done mode, sample jobs: model or default")
    parser.add_argument("--exploratory", action="store_true",
                        help="no effect since 2026-10-28: Phase 2 runs whatever Gate 2 "
                             "says, with the verdict as a note (kept so the commands "
                             "of earlier runs still work)")
    parser.add_argument("--require-rules", action="store_true",
                        help="a missing rule set is a refusal, not a warning")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)

    if args.mode == "done":
        seed = args.seed if args.seed is not None else args.seeds[0]
        folder = job_folder(card, seed, args.job, stage=args.stage,
                            setting=args.setting, smoke=args.smoke)
        if (folder / "DONE").exists():
            print(f"[skip] {folder} already has DONE; no GPU needed (CLAUDE.md).")
            return 0
        return 1

    if args.mode == "frame-hash":
        seed = args.seed if args.seed is not None else args.seeds[0]
        value = frame_hash(card, seed, smoke=args.smoke)
        if not value:
            print(f"[plan] no recorded augmented-frame hash for seed {seed}", file=sys.stderr)
            return 1
        print(value)
        return 0

    # The shell modes are captured with ``$(...)``, so only the variables may
    # reach stdout. Everything else -- including the row ``import smote`` prints
    # (vanilla quirk #13) and the preflight report -- goes to stderr, where the
    # pipeline's own log shows it.
    if args.mode in ("paths", "env"):
        seed = args.seed if args.seed is not None else args.seeds[0]
        with contextlib.redirect_stdout(sys.stderr):
            if args.mode == "paths":
                values = job_paths(card, seed, smoke=args.smoke)
                refused = False
            else:
                result = preflight(
                    card, args.seeds, phase=args.phase, smoke=args.smoke,
                    require_rules=args.require_rules,
                    exploratory=args.exploratory,
                )
                print_check(result)
                values = pipeline_env(card, args.seeds, phase=args.phase, smoke=args.smoke)
                refused = not result["ok"]
        print_shell(values)
        return 2 if refused else 0

    result = preflight(
        card, args.seeds, phase=args.phase, smoke=args.smoke,
        require_rules=args.require_rules,
        exploratory=args.exploratory,
    )
    if args.mode == "check":
        print_check(result)
    elif args.mode == "json":
        print(json.dumps(result, indent=2, default=str))
    else:
        if not result["ok"]:
            print_check(result)
            return 2
        print("\n".join(matrix(card, args.seeds, phase=args.phase, smoke=args.smoke)))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
