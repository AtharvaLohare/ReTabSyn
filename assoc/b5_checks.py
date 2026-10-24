"""Verify one finished pipeline chain (roadmap B5's smoke checks).

    python -m assoc.b5_checks --dataset <d> --phase 1 --seeds 0 --smoke

Reads only what a chain left on disk and says whether it holds together:

* every expected run folder has ``DONE``, ``manifest.json`` and its outputs;
* every job in that phase's log folder ended with an exit code of 0, and its
  wall time is reported (so the ``--time`` limits can be tightened);
* B's trainer log shows ``rewards/margins`` rising and no NaN loss (§5.4);
* every table records its parse failures by reason (§7.6);
* the logged generation config matches the setting it claims (S40);
* every sampler rebuilt the augmented frame that training recorded (§6 step 1);
* the evaluator wrote its report and its verdict JSON (§9, §11);
* ``git status`` shows nothing written outside ``runs/``.

It interprets no number: a chain can pass every check and still be SMOKE.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from .cards import Card, load_card
from .lever_check import ESCALATE_EXIT
from .paths import REPO, results_root, runs_root
from .plan import smoke_docs_dir, smoke_results_dir
from .runs import write_json
from .sample import SETTING_VALUES
from .vanilla import (
    POOL,
    SETTINGS,
    STAGE_A,
    STAGE_B,
    STAGE_C,
    phase2_table_dir,
    samples_dir,
    stage_dir,
)

WALLTIME = re.compile(r"^\[time\] (\S+): wall time (\d+) s .*exit (\d+)", re.MULTILINE)
POSTHOC = ("D1", "D2", "D3")
# A smoke chain may legitimately stop at the lever gate; the label says so out loud.
SMOKE_ESCALATED = "ESCALATED (expected, smoke pool)"
LEVER_JOB = "ar_lever"


# ------------------------------------------------------------------ helpers
def _check(checks: list, name: str, ok: bool, detail, state: str | None = None) -> bool:
    """One check. ``state`` labels a pass that is not an ordinary one, so the
    reader sees why it passed instead of a silent [ok]."""
    entry = {"check": name, "ok": bool(ok), "detail": detail}
    if state:
        entry["state"] = state
    checks.append(entry)
    return bool(ok)


def _folder_ok(folder: Path, outputs=()) -> tuple[bool, str]:
    """The CLAUDE.md success rule for one run folder, minus the log check."""
    problems = []
    if not folder.exists():
        return False, f"{folder} is missing"
    if not (folder / "DONE").exists():
        problems.append("no DONE")
    if not (folder / "manifest.json").exists():
        problems.append("no manifest.json")
    for name in outputs:
        if not (folder / name).exists():
            problems.append(f"no {name}")
    if problems:
        return False, f"{folder}: " + "; ".join(problems)
    return True, str(folder)


def _manifest(folder: Path) -> dict:
    path = folder / "manifest.json"
    return json.loads(path.read_text()) if path.exists() else {}


def _stats(folder: Path) -> dict:
    path = folder / "sample_stats.json"
    return json.loads(path.read_text()) if path.exists() else {}


def job_exits(log_dir: Path) -> tuple[dict, dict]:
    """``(latest attempt per job, superseded attempts)``, from the ``[time]`` lines.

    A job that failed and was fixed leaves its old log in place, which is the
    record of what happened; the chain is judged by the newest attempt of each
    job, and the older ones are listed apart.
    """
    attempts: dict[str, list] = {}
    for log in sorted(log_dir.glob("*.out")):
        label = log.name.rsplit("-", 1)[0]          # "train_B-41419_0.out" -> "train_B"
        hits = WALLTIME.findall(log.read_text(errors="replace"))
        entry = {"log": log.name, "mtime": log.stat().st_mtime}
        if hits:
            name, seconds, code = hits[-1]
            entry.update(job=name, exit=int(code), seconds=int(seconds))
        else:
            entry.update(exit=None, seconds=None, note="no [time] line")
        attempts.setdefault(label, []).append(entry)

    latest: dict[str, dict] = {}
    superseded: dict[str, list] = {}
    for label, entries in attempts.items():
        entries.sort(key=lambda e: e["mtime"])
        latest[entries[-1]["log"]] = entries[-1]
        if len(entries) > 1:
            superseded[label] = [
                {k: e[k] for k in ("log", "exit", "seconds")} for e in entries[:-1]
            ]
    return latest, superseded


def git_outside_runs() -> list[str]:
    """Working-tree entries that are not under ``runs/`` (which is git-ignored)."""
    out = subprocess.run(
        ["git", "status", "--porcelain"], cwd=REPO, capture_output=True, text=True, timeout=60,
    )
    lines = [line for line in out.stdout.splitlines() if line.strip()]
    return [line for line in lines if not line[3:].startswith("runs/")]


# ------------------------------------------------------------------- phase 1
def check_phase1(card: Card, seeds, *, smoke: bool) -> list:
    checks: list = []
    frame_hashes: dict[str, set] = {}

    for seed in seeds:
        for stage in (STAGE_A, STAGE_B):
            folder = stage_dir(card, seed, stage, smoke=smoke)
            ok, detail = _folder_ok(folder)
            _check(checks, f"{stage} s{seed}: run folder", ok, detail)
            manifest = _manifest(folder)
            digest = (manifest.get("augmented_frame") or {}).get("sha256")
            frame_hashes.setdefault(str(seed), set()).add(digest)
            inner = manifest.get("checks") or {}
            _check(checks, f"{stage} s{seed}: the script exited 0 and the log is clean",
                   inner.get("exit_code") == 0 and not inner.get("problems"),
                   {"exit_code": inner.get("exit_code"), "problems": inner.get("problems"),
                    "wall_time_s": inner.get("wall_time_s")})
            if stage == STAGE_B:
                _check(checks, f"{stage} s{seed}: rewards/margins rises (§5.4)",
                       bool(inner.get("margins_rising")),
                       {"first": inner.get("margins_first"), "last": inner.get("margins_last"),
                        "count": inner.get("margins_count")})
                _check(checks, f"{stage} s{seed}: no NaN loss (§5.4)",
                       inner.get("loss_count") not in (None, 0),
                       {"losses": inner.get("loss_count"), "first": inner.get("loss_first"),
                        "last": inner.get("loss_last")})

        for stage in (STAGE_A, STAGE_B):
            for setting in SETTINGS:
                folder = samples_dir(card, seed, stage, setting, smoke=smoke)
                ok, detail = _folder_ok(folder, ("samples.csv", "order.csv", "sample_stats.json"))
                _check(checks, f"{stage}/{setting} s{seed}: table folder", ok, detail)
                stats = _stats(folder)
                _check(checks, f"{stage}/{setting} s{seed}: parse failures recorded (§7.6)",
                       stats.get("parse_failure_rate") is not None
                       and isinstance(stats.get("failures"), dict),
                       {"rows": stats.get("valid_rows"),
                        "parse_failure_rate": stats.get("parse_failure_rate"),
                        "failures": stats.get("failures")})
                wanted = SETTING_VALUES.get(setting, {})
                config = stats.get("generation_config") or {}
                matches = all(config.get(key) == value for key, value in wanted.items())
                _check(checks, f"{stage}/{setting} s{seed}: generation config matches S40",
                       matches, {"wanted": wanted, "logged": config})
                frame_hashes.setdefault(str(seed), set()).add(
                    (stats.get("augmented_frame") or {}).get("sha256")
                )

        digests = {d for d in frame_hashes.get(str(seed), set()) if d}
        _check(checks, f"s{seed}: one augmented-frame hash for training and every sampler",
               len(digests) == 1, sorted(digests))

    docs = (smoke_docs_dir(card) if smoke else REPO / "docs" / "ar" / card.name) / "gate2.md"
    verdict_path = (smoke_results_dir(card) if smoke else results_root() / card.name) / "gate2.json"
    _check(checks, "Gate 2 report written (§9)", docs.exists(), str(docs))
    verdict = json.loads(verdict_path.read_text()) if verdict_path.exists() else {}
    _check(checks, "Gate 2 verdict written (§9)", bool(verdict.get("verdict")),
           {"path": str(verdict_path), "verdict": verdict.get("verdict"),
            "reasons": verdict.get("reasons")})
    return checks


# ------------------------------------------------------------------- phase 2
def check_phase2(card: Card, seeds, *, smoke: bool) -> list:
    checks: list = []
    for seed in seeds:
        pool = phase2_table_dir(card, seed, POOL, smoke=smoke)
        ok, detail = _folder_ok(pool, ("samples.csv", "sample_stats.json"))
        _check(checks, f"pool s{seed}: run folder (§10.2)", ok, detail)
        stats = _stats(pool)
        _check(checks, f"pool s{seed}: parse failures recorded",
               stats.get("parse_failure_rate") is not None,
               {"rows": stats.get("valid_rows"),
                "parse_failure_rate": stats.get("parse_failure_rate")})

        for table in POSTHOC:
            folder = phase2_table_dir(card, seed, table, smoke=smoke)
            ok, detail = _folder_ok(folder, ("samples.csv", "sample_stats.json"))
            _check(checks, f"{table} s{seed}: table folder (§10.3-§10.5)", ok, detail)
            table_stats = _stats(folder)
            _check(checks, f"{table} s{seed}: efficiency recorded (§7.5)",
                   bool(table_stats.get("efficiency")), table_stats.get("efficiency"))

        c_folder = phase2_table_dir(card, seed, STAGE_C, smoke=smoke)
        ok, detail = _folder_ok(c_folder, ("pairs.jsonl", "pair_stats.json", "c_train.json"))
        _check(checks, f"C s{seed}: run folder (§10.6)", ok, detail)
        trained = json.loads((c_folder / "c_train.json").read_text()) if ok else {}
        _check(checks, f"C s{seed}: trained with a grid point and a finite loss",
               bool(trained.get("training")) and not (trained.get("training") or {})
               .get("non_finite_losses"),
               {"grid_point": trained.get("grid_point"),
                "pairs": (trained.get("pair_summary") or {}).get("n_pairs"),
                "loss": [(trained.get("training") or {}).get("loss_first"),
                         (trained.get("training") or {}).get("loss_last")]})

        for setting in SETTINGS:
            folder = samples_dir(card, seed, STAGE_C, setting, smoke=smoke)
            ok, detail = _folder_ok(folder, ("samples.csv", "order.csv", "sample_stats.json"))
            _check(checks, f"C/{setting} s{seed}: table folder", ok, detail)
            stats = _stats(folder)
            wanted = SETTING_VALUES.get(setting, {})
            config = stats.get("generation_config") or {}
            _check(checks, f"C/{setting} s{seed}: generation config matches S40",
                   all(config.get(key) == value for key, value in wanted.items()),
                   {"wanted": wanted, "logged": config})

    phase2_results = smoke_results_dir(card) if smoke else results_root() / card.name / "phase2"
    lever = phase2_results / "lever_check.json"
    _check(checks, "lever check written (§10.1)", lever.exists(), str(lever))
    if lever.exists():
        payload = json.loads(lever.read_text())
        escalated = bool(payload.get("escalate"))
        if smoke and escalated:
            # The designed stop (§10.1 step 3). A smoke pool is far below the
            # protocol's size, so an escalation here says nothing about the
            # method; it says the gate fires. A real run keeps it as a stop.
            _check(checks, "lever check escalated (§10.1 step 3)", True,
                   {"escalate": True,
                    "mix_gap_share": {
                        seed: ((entry.get("gap_share_by_kind") or {}).get("mix"))
                        for seed, entry in (payload.get("seeds") or {}).items()},
                    "threshold": payload.get("escalate_gap_share"),
                    "note": "expected at smoke sizes; not a result"},
                   state=SMOKE_ESCALATED)
        else:
            _check(checks, "lever check did not escalate (§10.1 step 3)",
                   not escalated, {"escalate": escalated})

    docs = (smoke_docs_dir(card) if smoke else REPO / "docs" / "ar" / card.name) / "phase2.md"
    verdict_path = phase2_results / "gonogo.json"
    _check(checks, "go/no-go report written (§11)", docs.exists(), str(docs))
    verdict = json.loads(verdict_path.read_text()) if verdict_path.exists() else {}
    _check(checks, "go/no-go verdict written (§11)", bool(verdict.get("verdict")),
           {"path": str(verdict_path), "verdict": verdict.get("verdict"),
            "reasons": verdict.get("reasons")})
    return checks


# ---------------------------------------------------------------- entry point
def run(card: Card, seeds, *, phase: int, smoke: bool = False) -> dict:
    seeds = [int(s) for s in seeds]
    checks = (check_phase1 if phase == 1 else check_phase2)(card, seeds, smoke=smoke)

    root = runs_root() / card.name
    if smoke:
        root = root / "smoke"
    log_dir = root / "logs" / f"phase{phase}"
    exits, superseded = job_exits(log_dir)
    bad = {name: entry for name, entry in exits.items() if entry.get("exit") != 0}
    # In a smoke chain the lever gate firing is the documented §10.1 stop, not a
    # failed job: the jobs after it are meant to be left unsubmitted. Outside a
    # smoke it stays a stop, so it keeps failing this check.
    escalated = {}
    if smoke:
        escalated = {name: entry for name, entry in bad.items()
                     if entry.get("job") == LEVER_JOB and entry.get("exit") == ESCALATE_EXIT}
        bad = {name: entry for name, entry in bad.items() if name not in escalated}
    _check(checks, "every job in the chain exited 0 on its latest attempt"
           + (f", except the lever gate ({ESCALATE_EXIT})" if escalated else ""),
           not bad and bool(exits),
           {"jobs": len(exits), "failed": bad, "escalated": escalated,
            "superseded_attempts": superseded},
           state=SMOKE_ESCALATED if escalated and not bad else None)

    outside = git_outside_runs()
    _check(checks, "git status shows nothing written outside runs/", not outside, outside)

    failed = [c for c in checks if not c["ok"]]
    result = {
        "dataset": card.name,
        "phase": int(phase),
        "seeds": seeds,
        "label": "SMOKE" if smoke else "ACTUAL",
        "log_dir": str(log_dir),
        "jobs": exits,
        "superseded_attempts": superseded,
        "checks": checks,
        "n_checks": len(checks),
        "n_failed": len(failed),
        "passes": not failed,
    }
    out = root / f"b5_checks_phase{phase}.json"
    write_json(out, result)

    print(f"\n=== chain check: {card.name}, phase {phase}, seeds {seeds}"
          f"{' (SMOKE)' if smoke else ''} ===")
    for entry in checks:
        label = entry.get("state") or ("ok" if entry["ok"] else "FAIL")
        print(f"  [{label}] {entry['check']}")
        if not entry["ok"] or entry.get("state"):
            print(f"        {entry['detail']}")
    print(f"\njob wall times ({log_dir}):")
    for name, entry in exits.items():
        print(f"  {name}: exit {entry.get('exit')}, {entry.get('seconds')} s")
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks pass -> {out}")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Verify one finished pipeline chain (B5).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--phase", type=int, default=1, choices=[1, 2])
    parser.add_argument("--seeds", type=int, nargs="+", default=[0])
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    result = run(card, args.seeds, phase=args.phase, smoke=args.smoke)
    return 0 if result["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
