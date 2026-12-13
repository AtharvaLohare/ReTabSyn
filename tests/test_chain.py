"""The one-at-a-time job chain (slurm/ar/chain_lib.sh) against a fake sbatch.

Since the 2026-12-03 maintenance a user may have at most two jobs (one running,
one pending). These tests never call the real scheduler: `sbatch` and `squeue`
are replaced by small scripts on PATH that record what they were asked.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LIB = REPO / "slurm" / "ar" / "chain_lib.sh"
PIPELINE = REPO / "slurm" / "ar" / "pipeline.sh"

FAKE_SBATCH = """#!/usr/bin/env bash
# Records its arguments and the chain folder it exports; prints a job id.
if [ -f "$FAKE/refuse" ]; then echo "sbatch: error: QOSMaxSubmitJobPerUserLimit" >&2; exit 1; fi
n=$(( $(cat "$FAKE/count" 2>/dev/null || echo 100) + 1 ))
echo "$n" > "$FAKE/count"
printf '%s\\n' "$*" >> "$FAKE/calls"
printf '%s %s\\n' "${SLURM_ARRAY_TASK_ID:-unset}" "${CUDA_VISIBLE_DEVICES:-unset}" >> "$FAKE/env"
if [ -f "$FAKE/warn" ]; then echo "sbatch: warning: something harmless" >&2; fi
echo "$n"
"""

FAKE_SQUEUE = """#!/usr/bin/env bash
# Prints the requested id if it is listed in $FAKE/running.
while [ $# -gt 0 ]; do case "$1" in -j) id="$2"; shift 2;; *) shift;; esac; done
grep -qx "${id:-none}" "$FAKE/running" 2>/dev/null && echo "$id"
exit 0
"""


def _setup(tmp_path: Path) -> dict:
    fake = tmp_path / "fake"
    bin_ = fake / "bin"
    bin_.mkdir(parents=True)
    for name, body in (("sbatch", FAKE_SBATCH), ("squeue", FAKE_SQUEUE)):
        path = bin_ / name
        path.write_text(body)
        path.chmod(0o755)
    env = dict(os.environ)
    env.update(
        PATH=f"{bin_}:{env['PATH']}",
        FAKE=str(fake),
        REPO=str(tmp_path),
        RUNS=str(tmp_path / "runs"),
        AR_CHAIN_DIR=str(tmp_path / "runs" / "_chain"),
    )
    env.pop("SLURM_JOB_ID", None)
    env.pop("SLURM_ARRAY_JOB_ID", None)
    return env


def _bash(script: str, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", "-c", f"set -euo pipefail; source '{LIB}'; {script}"],
        env=env, capture_output=True, text=True, check=False,
    )


def _calls(env: dict) -> list[str]:
    path = Path(env["FAKE"]) / "calls"
    return path.read_text().splitlines() if path.exists() else []


def _queue(env: dict) -> list[str]:
    path = Path(env["AR_CHAIN_DIR"]) / "queue"
    return [line.split("\t")[0] for line in path.read_text().splitlines()] if path.exists() else []


def _enqueue_three(env: dict) -> None:
    out = _bash(
        "ar_chain_enqueue d:prepare --job-name=ar_prepare /x/prepare.sbatch d '0,1' -; "
        "ar_chain_enqueue d:train_A_s0 --array=0 /x/train_A.sbatch d auto -; "
        "ar_chain_enqueue d:score_s0 --job-name='a b' /x/score.sbatch d 0 - 1",
        env,
    )
    assert out.returncode == 0, out.stderr


def test_kick_submits_only_the_head(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    out = _bash("ar_chain_kick", env)
    assert out.returncode == 0, out.stderr
    calls = _calls(env)
    assert len(calls) == 1, "only one job may be submitted at a time"
    assert "/x/prepare.sbatch d 0,1 -" in calls[0]
    assert f"--export=ALL,AR_CHAIN_DIR={env['AR_CHAIN_DIR']}" in calls[0]
    assert _queue(env) == ["d:train_A_s0", "d:score_s0"]
    active = (Path(env["AR_CHAIN_DIR"]) / "active").read_text().split("\t")
    assert active[:2] == ["101", "d:prepare"]


def test_kick_waits_while_the_active_job_is_still_in_squeue(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    _bash("ar_chain_kick", env)
    (Path(env["FAKE"]) / "running").write_text("101\n")
    out = _bash("ar_chain_kick", env)
    assert out.returncode == 0
    assert len(_calls(env)) == 1, "a second kick must not submit while job 101 is alive"


def test_a_successful_job_submits_the_next_and_keeps_arguments_intact(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    _bash("ar_chain_kick", env)
    for job_id in ("101", "102"):
        out = _bash(f"SLURM_JOB_ID={job_id} ar_chain_on_exit 0", env)
        assert out.returncode == 0, out.stderr
    calls = _calls(env)
    assert len(calls) == 3
    assert "--array=0 /x/train_A.sbatch d auto -" in calls[1]
    assert "--job-name=a b /x/score.sbatch" in calls[2], "a quoted argument must survive the queue"
    assert _queue(env) == []
    out = _bash("SLURM_JOB_ID=103 ar_chain_on_exit 0", env)
    assert out.returncode == 0
    assert len(_calls(env)) == 3
    assert not (Path(env["AR_CHAIN_DIR"]) / "active").exists(), "an empty queue ends the chain"


def test_a_failed_job_halts_the_chain_and_resume_retries_it(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    _bash("ar_chain_kick", env)
    out = _bash("SLURM_JOB_ID=101 ar_chain_on_exit 1", env)
    assert out.returncode == 0
    halted = Path(env["AR_CHAIN_DIR"]) / "halted"
    assert halted.exists() and "d:prepare" in halted.read_text()
    assert _queue(env) == ["d:prepare", "d:train_A_s0", "d:score_s0"], "the failed step goes back to the head"
    assert len(_calls(env)) == 1
    assert _bash("ar_chain_kick", env).returncode != 0, "a halted chain must not move on its own"
    assert len(_calls(env)) == 1
    assert _bash("ar_chain_resume", env).returncode == 0
    assert not halted.exists()
    assert len(_calls(env)) == 2 and "/x/prepare.sbatch" in _calls(env)[1]


def test_a_job_outside_the_chain_never_advances_it(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    _bash("ar_chain_kick", env)
    _bash("SLURM_JOB_ID=999 ar_chain_on_exit 0", env)
    _bash("ar_chain_on_exit 0", env)            # not inside a job at all
    assert len(_calls(env)) == 1
    assert _queue(env) == ["d:train_A_s0", "d:score_s0"]


def test_a_refused_submission_halts_and_keeps_the_step(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    (Path(env["FAKE"]) / "refuse").write_text("")
    out = _bash("ar_chain_kick", env)
    assert out.returncode != 0
    halted = (Path(env["AR_CHAIN_DIR"]) / "halted").read_text()
    assert "refused" in halted and "QOSMaxSubmitJobPerUserLimit" in halted
    assert _queue(env)[0] == "d:prepare"


def test_the_launcher_queues_one_job_per_seed_in_order(tmp_path):
    env = _setup(tmp_path)
    logs = tmp_path / "logs"
    logs.mkdir()
    script = (
        f"source '{PIPELINE}'; AR_LOGS='{logs}'; AR_RECORD='{logs}/rec.txt'; AR_DRY=0; "
        "AR_DATASET=d; : > \"$AR_RECORD\"; "
        "a=$(ar_pipeline_submit train_A train_A.sbatch 01:00:00 123 0,1,2 d auto -); "
        "b=$(ar_pipeline_submit score_s0 score.sbatch 02:00:00 \"$a\" - d 0 - 1); "
        "echo \"$a $b\""
    )
    out = _bash(script, env)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == ["QUEUED", "QUEUED"]
    assert _queue(env) == ["d:train_A_s0", "d:train_A_s1", "d:train_A_s2", "d:score_s0"]
    text = (Path(env["AR_CHAIN_DIR"]) / "queue").read_text()
    assert "--dependency" not in text, "the queue order replaces afterok"
    assert "--array=1" in text and "--array=0\\,1" not in text
    assert _calls(env) == [], "queueing alone submits nothing"


def test_every_job_advances_the_chain_from_its_exit_trap():
    common = (REPO / "slurm" / "ar" / "common.sh").read_text()
    start = common.index("ar_walltime() {")
    assert "ar_chain_on_exit" in common[start:common.index("\n}\n", start)]
    assert 'source "${AR_COMMON_DIR}/chain_lib.sh"' in common


def test_cpu_task_job_carries_the_four_mandatory_fields():
    text = (REPO / "slurm" / "ar" / "cpu_task.sbatch").read_text()
    for field in ("--partition=p100-standalone", "--ntasks=1", "--cpus-per-task=",
                  "--mem=", "--gres=gpu:0", "--time="):
        assert f"#SBATCH {field}" in text, field
    assert "--nodelist" not in text, "CPU jobs stay off the GPU node"
    assert "trap 'ar_walltime" in text


def test_the_next_step_does_not_inherit_the_finished_job_seed_or_device(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    _bash("ar_chain_kick", env)
    out = _bash("SLURM_JOB_ID=101 SLURM_ARRAY_TASK_ID=2 CUDA_VISIBLE_DEVICES=0 "
                "ar_chain_on_exit 0", env)
    assert out.returncode == 0, out.stderr
    seen = (Path(env["FAKE"]) / "env").read_text().splitlines()
    assert seen[-1] == "unset unset", "SLURM_* and the GPU of the finished job must be dropped"


def test_a_warning_from_sbatch_does_not_spoil_the_job_id(tmp_path):
    env = _setup(tmp_path)
    _enqueue_three(env)
    (Path(env["FAKE"]) / "warn").write_text("")
    assert _bash("ar_chain_kick", env).returncode == 0
    active = (Path(env["AR_CHAIN_DIR"]) / "active").read_text().split("\t")
    assert active[0] == "101"
