"""The batch pipelines: job scripts, time limits, preflight refusals (roadmap B5).

Everything here is static or in-process: no job is submitted and no model runs.
The chain itself is proven by the SMOKE runs recorded in ``status.md`` §2.10.
"""
from __future__ import annotations

import json
import pathlib
import re
import stat

import pytest
import yaml

from assoc import plan
from assoc.cards import sha256_file
from assoc.config import load_phase2_config, phase2_path
from assoc.paths import REPO
from assoc.vanilla import SETTINGS

from tests.conftest import base_card, card_from, write_csv

JOB_DIR = REPO / "slurm" / "ar"
PIPELINES = ("run_phase1.sh", "run_phase2.sh")
SMOKE_CONFIG = REPO / plan.SMOKE_PHASE2_CONFIG

# The smoke config may differ from the real one in sizes only (roadmap B5).
SMOKE_SIZE_KEYS = {
    ("pool", "rows"),
    ("baselines", "rows"),
    ("pairs", "max_pairs_per_item"),
    ("pairs", "n_pairs"),
    ("tuning", "sample_rows"),
}


# ----------------------------------------------------------- the job scripts
@pytest.mark.parametrize("job", sorted(plan.JOB_MINUTES))
def test_every_job_type_has_a_script(job):
    assert (JOB_DIR / f"{job}.sbatch").exists(), f"no job script for {job}"


@pytest.mark.parametrize("job", sorted(plan.JOB_MINUTES))
def test_job_script_shape(job):
    path = JOB_DIR / f"{job}.sbatch"
    text = path.read_text()
    assert path.stat().st_mode & stat.S_IXUSR, f"{path.name} is not executable"
    assert text.startswith("#!/usr/bin/env bash")
    assert "set -euo pipefail" in text
    assert f"#SBATCH --job-name=ar_{job}" in text
    assert re.search(r"^#SBATCH --partition=(dgxv100|p100-standalone)$", text, re.MULTILINE), "partitions since the 2026-12-03 maintenance"
    # The cluster refuses a job without CPU, memory, GPU count and wall time (HPC Manual §3).
    assert "#SBATCH --ntasks=1" in text
    assert re.search(r"^#SBATCH --cpus-per-task=\d+$", text, re.MULTILINE)
    assert re.search(r"^#SBATCH --mem=\d+G$", text, re.MULTILINE), "no --mem"
    assert re.search(r"^#SBATCH --gres=gpu:[01]$", text, re.MULTILINE), "no explicit GPU count"
    assert re.search(r"^#SBATCH --time=\d\d:\d\d:\d\d$", text, re.MULTILINE), "no --time default"
    assert "#SBATCH --output=" in text and "#SBATCH --error=" in text
    assert "slurm/ar/common.sh" in text, "a job must take its paths from common.sh"
    # The shared convention: dataset, seeds, tolerate, then the job's own arguments.
    assert 'DATASET="${1:?${USAGE}}"' in text
    assert 'SEEDS="${2:?${USAGE}}"' in text
    assert 'TOLERATE="${3:?${USAGE}}"' in text
    assert f"trap 'ar_walltime ar_{job}' EXIT" in text, "a job must log its wall time"
    assert "python -m assoc." in text, "a job must call an entry point, never the model code"


@pytest.mark.parametrize("job", sorted(plan.JOB_MINUTES))
def test_gpu_jobs_ask_for_one_gpu_and_cpu_jobs_for_none(job):
    text = (JOB_DIR / f"{job}.sbatch").read_text()
    wants_gpu = plan.JOB_MINUTES[job]["gpu"]
    if wants_gpu:
        assert "#SBATCH --gres=gpu:1" in text, f"{job} is a GPU job"
        assert "#SBATCH --nodelist=dgx-v100-01" in text, "the usable GPU node (CLAUDE.md)"
        assert "#SBATCH --partition=dgxv100" in text, "GPU jobs stay on the V100 node every result so far used"
    else:
        assert "#SBATCH --gres=gpu:0" in text, f"{job} is a CPU job: zero GPUs, stated explicitly"
        assert "#SBATCH --partition=p100-standalone" in text, "CPU jobs stay off the DGX GPU nodes (HPC Manual)"
        assert "--nodelist" not in text


def test_only_the_evaluators_and_tuning_accept_a_smoke_tolerance():
    """``ar_run`` may soften an exit code; every other job must pass it through."""
    tolerant = {job for job in plan.JOB_MINUTES
                if "ar_run " in (JOB_DIR / f"{job}.sbatch").read_text()}
    assert tolerant == {"gate2", "gonogo", "tune"}


def test_a_dataset_name_never_appears_in_a_pipeline_script():
    """G1 again, for the files the G1 scan reaches only as words."""
    for name in PIPELINES + ("pipeline.sh",):
        text = (JOB_DIR / name).read_text()
        assert "--dataset" in text
        assert "adult" not in text.lower().replace("default", "")


# ------------------------------------------------------------ the pipelines
@pytest.mark.parametrize("name", PIPELINES)
def test_pipeline_shape(name):
    path = JOB_DIR / name
    text = path.read_text()
    assert path.stat().st_mode & stat.S_IXUSR, f"{name} is not executable"
    assert "set -euo pipefail" in text
    assert "pipeline.sh" in text and "common.sh" in text
    assert "--smoke" in text and "--dry-run" in text
    # The preflight runs before anything is submitted.
    assert text.index("ar_pipeline_plan") < text.index("ar_pipeline_submit")


def test_pipeline_refuses_when_the_preflight_refuses():
    text = (JOB_DIR / "pipeline.sh").read_text()
    assert "--mode env --require-rules" in text
    assert "exit 2" in text
    assert "--dependency=afterok:" in text


def test_exploratory_is_threaded_through_the_launchers_and_defaults_off():
    """The override has to reach `assoc.plan`, and has to be off unless asked for.

    `assoc.plan` already refuses to launch Phase 2 on a non-GO Gate 2; the flag
    is useless if the shell never passes it on, and dangerous if the shell turns
    it on by itself.
    """
    text = (JOB_DIR / "pipeline.sh").read_text()
    assert "AR_EXPLORATORY=0" in text, "the override must default to off"
    assert "--exploratory) AR_EXPLORATORY=1" in text
    assert '"${AR_EXPLORATORY_ARGS[@]}")"' in text, "the env call must pass it on"
    for name in PIPELINES:
        launcher = (JOB_DIR / name).read_text()
        assert '"${AR_EXPLORATORY_ARGS[@]}"' in launcher, (
            f"{name}'s --mode matrix call must pass the override too, or the "
            f"dry run disagrees with what the chain would really do"
        )


def test_phase1_pipeline_submits_the_whole_matrix():
    text = (JOB_DIR / "run_phase1.sh").read_text()
    for job in ("prepare.sbatch", "train_A.sbatch", "train_B.sbatch", "sample.sbatch",
                "score.sbatch", "gate2.sbatch"):
        assert job in text
    for setting in SETTINGS:
        assert setting in text
    assert "pool.sbatch" not in text


def test_phase2_pipeline_submits_the_whole_matrix():
    text = (JOB_DIR / "run_phase2.sh").read_text()
    for job in ("pool.sbatch", "lever.sbatch", "d123.sbatch", "tune.sbatch",
                "train_C.sbatch", "sample.sbatch", "score.sbatch", "gonogo.sbatch"):
        assert job in text
    # The lever check comes before D1-D3, the tuning grid and C (§10.1 "first").
    assert text.index("lever.sbatch") < text.index("d123.sbatch") < text.index("gonogo.sbatch")
    assert text.index("lever.sbatch") < text.index("tune.sbatch") < text.index("train_C.sbatch")


def test_phase2_abc_only_leaves_out_lever_d_and_gonogo():
    """--abc-only (the user, 2026-11-28): pools, C and the C variants only."""
    assert "--abc-only) AR_ABC_ONLY=1" in (JOB_DIR / "pipeline.sh").read_text()
    text = (JOB_DIR / "run_phase2.sh").read_text()
    guard = text.index('if [ "${AR_ABC_ONLY}" -eq 1 ]; then')
    else_ = text.index("else", guard)
    fi = text.index("\nfi\n", guard)
    # lever and D1-D3 are submitted only in the else branch of the guard
    assert else_ < text.index("lever.sbatch") < text.index("d123.sbatch") < fi
    # C's own score replaces score2, and the chain ends before the go/no-go
    assert '"score_C_s${seed}"' in text and "- C " in text
    stop = text.index("exit 0")
    assert text.index("train_C.sbatch") < stop < text.index("gonogo.sbatch")


def test_phase2_after_defaults_to_no_dependency():
    """--after (2026-12-03) only adds a dependency to the pools; absent, nothing changes."""
    helper = (JOB_DIR / "pipeline.sh").read_text()
    assert 'AR_AFTER="-"' in helper and 'AR_AFTER="${2}"' in helper
    text = (JOB_DIR / "run_phase2.sh").read_text()
    assert 'pool.sbatch "${AR_TIME_POOL}" "${AR_AFTER}"' in text
    assert text.count("AR_AFTER") == 1, "only the pools wait for --after"


# ------------------------------------------------------------- time limits
def test_time_limits_are_wall_clock_strings():
    for job in plan.JOB_MINUTES:
        for smoke in (False, True):
            limit = plan.time_limit(job, scale=1.0, smoke=smoke)
            assert re.fullmatch(r"\d\d:\d\d:00", limit), (job, limit)


def test_a_longer_row_gets_a_longer_limit_only_where_it_matters():
    scaled = plan.time_limit("train_A", scale=2.0)
    assert plan.time_limit("train_A", scale=1.0) == "02:30:00"
    assert scaled == "05:00:00"
    # A CPU job's cost is driven by row counts, not by the row's token length.
    assert plan.time_limit("score", scale=1.0) == plan.time_limit("score", scale=4.0)


def test_token_scale_never_shrinks_a_limit():
    assert plan.token_scale(plan.REFERENCE_ROW_TOKENS) == 1.0
    assert plan.token_scale(2 * plan.REFERENCE_ROW_TOKENS) == 2.0
    assert plan.token_scale(10) == 1.0


def test_a_smoke_limit_is_never_longer_than_the_real_one():
    for job in plan.JOB_MINUTES:
        assert plan.JOB_MINUTES[job]["smoke"] <= plan.JOB_MINUTES[job]["base"]


# --------------------------------------------------- the smoke Phase-2 config
def test_the_smoke_config_is_valid_and_differs_in_sizes_only():
    real = load_phase2_config(phase2_path())
    smoke = load_phase2_config(SMOKE_CONFIG)          # validated against the same schema
    differing = set()
    for section, values in real.items():
        for key, value in values.items():
            if smoke[section][key] != value:
                differing.add((section, key))
    assert differing == SMOKE_SIZE_KEYS, (
        "a smoke test may shrink sizes and nothing else (roadmap B5); "
        f"these keys differ: {sorted(differing)}"
    )


def test_the_smoke_config_keeps_the_approved_grid():
    real = load_phase2_config(phase2_path())
    smoke = load_phase2_config(SMOKE_CONFIG)
    assert smoke["tuning"]["grid"] == real["tuning"]["grid"]      # S74, approved once
    assert smoke["loss"] == real["loss"]                          # S72
    assert smoke["lever_check"] == real["lever_check"]            # §10.1
    assert smoke["noise_gate"] == real["noise_gate"]              # S76


def test_the_smoke_sizes_are_smaller_than_the_protocol_sizes():
    real = load_phase2_config(phase2_path())
    smoke = load_phase2_config(SMOKE_CONFIG)
    for section, key in SMOKE_SIZE_KEYS:
        assert smoke[section][key] < real[section][key], (section, key)
    assert plan.SMOKE_SAMPLE_ROWS < 10_000
    # Still a shrink of S32's 50 epochs and S34's 3, but not so small that the
    # model cannot write a row at all (§2.10).
    assert plan.SMOKE_EPOCHS < 50
    assert plan.SMOKE_EPOCHS_B < 3


# ---------------------------------------------------------------- preflight
@pytest.fixture
def tiny_run_tree(tmp_path, monkeypatch, tiny):
    """A card plus an empty runs/results tree the preflight can read."""
    csv, columns, numeric = tiny
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    return card


def _write_rules(card, seed, *, count, passes, smoke=False):
    folder = plan.rules_folder(card, seed, smoke=smoke)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "summary.json").write_text(json.dumps(
        {"gate1": {"count": count, "min_rules": 20, "passes": passes}}
    ))


def _write_context(card, seed, *, max_length, smoke=False):
    """Fill the S46 cache, so the preflight reads it instead of running SMOTE."""
    from assoc.vanilla import training_csv

    path = training_csv(card, seed, smoke=smoke)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv(path, ["a"], [[1]])
    (path.parent / plan.CONTEXT_CACHE).write_text(json.dumps({
        "csv": str(path),
        "csv_sha256": sha256_file(path),
        "entry": {"state": "measured", "max_length": max_length, "context": 1024,
                  "fits": max_length <= 1024},
    }))


def test_a_draft_card_is_refused_but_only_warned_about_in_a_smoke_test(tiny_run_tree, tmp_path):
    draft = card_from(tmp_path, dict(tiny_run_tree.raw, status="DRAFT"), name="draft")
    _write_rules(draft, 0, count=30, passes=True)
    _write_context(draft, 0, max_length=142)

    refused = plan.preflight(draft, [0], phase=1)
    assert not refused["ok"]
    assert any("CONFIRMED" in reason for reason in refused["refusals"])

    smoked = plan.preflight(draft, [0], phase=1, smoke=True)
    assert smoked["ok"]
    assert any("CONFIRMED" in warning for warning in smoked["warnings"])


def test_a_failed_gate1_is_a_note_not_a_refusal(tiny_run_tree):
    """Gates are checks, not deciders (the user, 2026-10-28): the run goes ahead
    and the verdict is named as a note."""
    card = tiny_run_tree
    _write_rules(card, 0, count=9, passes=False)
    _write_context(card, 0, max_length=142)

    result = plan.preflight(card, [0], phase=1)
    assert result["ok"] and not result["refusals"]
    assert any("GATE NOTE" in w and "Gate 1 count 9" in w for w in result["warnings"])
    assert plan.gate1_status(card, [0])["0"] == {
        "state": "recorded", "count": 9, "min_rules": 20, "passes": False
    }


def test_rules_that_were_never_mined_are_a_warning_until_they_are_required(tiny_run_tree):
    card = tiny_run_tree
    _write_context(card, 0, max_length=142)

    lenient = plan.preflight(card, [0], phase=1)
    assert lenient["ok"]
    assert any("Gate 1 is unknown" in warning for warning in lenient["warnings"])

    strict = plan.preflight(card, [0], phase=1, require_rules=True)
    assert not strict["ok"]


def test_a_row_that_does_not_fit_the_context_is_refused_even_in_a_smoke_test(tiny_run_tree):
    card = tiny_run_tree
    _write_rules(card, 0, count=30, passes=True)
    _write_context(card, 0, max_length=2048)
    _write_context(card, 0, max_length=2048, smoke=True)

    for smoke in (False, True):
        result = plan.preflight(card, [0], phase=1, smoke=smoke)
        assert not result["ok"], smoke
        assert any("S46" in reason for reason in result["refusals"])


def test_phase2_runs_with_or_without_a_go_and_notes_anything_but_go(tiny_run_tree):
    """Gates are checks, not deciders (the user, 2026-10-28): a missing or non-GO
    Gate 2 is a note; a GO needs no note."""
    from assoc.gate2 import VERDICT_GO, VERDICT_MIXED
    from assoc.paths import results_root

    card = tiny_run_tree
    _write_rules(card, 0, count=30, passes=True)
    _write_context(card, 0, max_length=142)

    def notes(result):
        return [w for w in result["warnings"] if "GATE NOTE" in w]

    missing = plan.preflight(card, [0], phase=2)
    assert missing["ok"] and any("not recorded" in w for w in notes(missing))

    folder = results_root() / card.name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "gate2.json").write_text(json.dumps({"verdict": VERDICT_MIXED}))
    mixed = plan.preflight(card, [0], phase=2)
    assert mixed["ok"] and any(VERDICT_MIXED in w for w in notes(mixed))

    (folder / "gate2.json").write_text(json.dumps({"verdict": VERDICT_GO}))
    go = plan.preflight(card, [0], phase=2)
    assert go["ok"] and not notes(go)


def test_the_context_cache_is_keyed_by_the_training_file(tiny_run_tree):
    from assoc.vanilla import training_csv

    card = tiny_run_tree
    _write_context(card, 0, max_length=142)
    assert plan.context_check(card, [0])["0"]["state"] == "cached"

    # A different training file must not be judged by the old measurement.
    path = training_csv(card, 0)
    write_csv(path, ["a"], [[2]])
    cached = json.loads((path.parent / plan.CONTEXT_CACHE).read_text())
    assert cached["csv_sha256"] != sha256_file(path)


# ------------------------------------------------------------- the dry runs
def test_the_phase1_matrix_prints_every_command(tiny_run_tree):
    card = tiny_run_tree
    lines = plan.phase1_matrix(card, [0, 1, 2])
    text = "\n".join(lines)
    required = text.split("## optional")[0]
    assert required.count("python -m assoc.sample") == 12      # §8.2: 4 tables x 3 seeds
    assert required.count("python -m assoc.train") == 6        # A and B per seed
    assert text.count("--stage Blib") == 2                     # optional, not submitted (S38)
    assert text.count("python -m assoc.score") == 15           # the floor and 4 tables per seed
    assert "python -m assoc.gate2" in text
    # The §5.3 command lines, with the §5.2 flags.
    assert text.count("§5.3:") == 6
    assert "pretrain.py" in text and "DPOFeatureAndTarget.py" in text
    for flag in ("--skip_final_sample", "--split_label", "--shuffle_data", "--save_strategy no",
                 "--pair_split_seed"):
        assert flag in text


def test_the_phase2_matrix_prints_every_command(tiny_run_tree):
    card = tiny_run_tree
    text = "\n".join(plan.phase2_matrix(card, [0, 1, 2]))
    assert text.count("--stage pool") == 3
    assert "python -m assoc.lever_check" in text
    assert "python -m assoc.posthoc" in text
    assert "python -m assoc.tune" in text
    assert text.count("python -m assoc.calibrate") == 3
    assert text.count("--stage C") == 6 + 6                    # 2 samples + 2 scores per seed
    assert "python -m assoc.gonogo" in text
    assert "--stage E" not in text and "S77" in text           # no E in the matrix (S77)


def test_a_smoke_matrix_only_shrinks_sizes(tiny_run_tree):
    card = tiny_run_tree
    full = "\n".join(plan.phase1_matrix(card, [0]))
    smoke = "\n".join(plan.phase1_matrix(card, [0], smoke=True))
    assert "--n 10000" in full and "--n 200" in smoke
    assert "--duration 50" in full and "--duration 1" in smoke
    assert "--smoke" in smoke and "--allow-short" in smoke
    # The settings themselves do not move.
    for flag in ("--batch_size 64", "--perturb_target_prob 0.5", "--N_aug -114514"):
        assert flag in full and flag in smoke


def test_the_pipeline_env_carries_every_size_a_script_needs(tiny_run_tree):
    card = tiny_run_tree
    _write_rules(card, 0, count=30, passes=True)
    _write_context(card, 0, max_length=142)
    env = plan.pipeline_env(card, [0], phase=1)
    for name in ("AR_DATASET", "AR_SEEDS", "AR_SEEDS_CSV", "AR_SAMPLE_ROWS", "AR_POOL_ROWS",
                 "AR_TABLE_ROWS", "AR_TUNING_SEED", "AR_PLAN_OK", "AR_MAX_LENGTH",
                 "AR_TIME_TRAIN_A", "AR_TIME_GONOGO"):
        assert name in env, name
    assert env["AR_SAMPLE_ROWS"] == 10_000
    smoke = plan.pipeline_env(card, [0], phase=1, smoke=True)
    assert smoke["AR_SAMPLE_ROWS"] == plan.SMOKE_SAMPLE_ROWS
    # An absolute path, because a job runs in its own working directory.
    assert str(smoke["AR_PHASE2_CONFIG"]).endswith(plan.SMOKE_PHASE2_CONFIG)
    assert pathlib.Path(smoke["AR_PHASE2_CONFIG"]).is_absolute()
    assert "--learning-rate" in smoke["AR_C_POINT"]
    assert str(smoke["AR_SMOKE_DOCS"]).endswith("smoke/docs")


def test_shell_values_are_quoted(tiny_run_tree):
    line = plan._shell("AR_X", "a b'c")
    assert line == "AR_X='a b'\\''c'"


def test_phase2_runs_without_a_go_and_names_the_verdict(tiny_run_tree):
    """Gates are checks, not deciders (the user, 2026-10-28).

    Phase 2 runs whatever Gate 2 says. The verdict is named in a GATE NOTE, the
    verdict on disk is never edited, and nothing invents a GO.
    """
    from assoc.gate2 import VERDICT_MIXED
    from assoc.paths import results_root

    card = tiny_run_tree
    _write_rules(card, 0, count=30, passes=True)
    _write_context(card, 0, max_length=142)
    folder = results_root() / card.name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "gate2.json").write_text(json.dumps({"verdict": VERDICT_MIXED}))

    result = plan.preflight(card, [0], phase=2)
    assert result["ok"] and not result["refusals"]              # it runs
    warning = "\n".join(result["warnings"])
    assert "GATE NOTE" in warning and VERDICT_MIXED in warning   # naming the real verdict
    assert json.loads((folder / "gate2.json").read_text())["verdict"] == VERDICT_MIXED
    assert plan.gate2_verdict(card)["is_go"] is False
