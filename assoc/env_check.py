"""Environment check: run the UNMODIFIED vanilla A and B on a tiny slice.

    python -m assoc.env_check --dataset <name> [--rows 50]

It proves the locked environment can actually train both stages, before any
real run. Nothing here is a result: outputs live in ``runs/env_check/`` and are
labelled SMOKE. The vanilla scripts are called exactly as they are on ``main``
-- the protocol §5.2 flags do not exist yet (they arrive in roadmap B3).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from .cards import Card, load_card
from .data import DataError
from .paths import REPO, runs_root
from .runs import RunRecorder, is_done, package_versions, seed_all, slurm_info

LLM = "gpt2"                      # S31, already cached under ~/.cache/huggingface
TRACEBACK = re.compile(r"Traceback \(most recent call last\)|^\s*\w*Error:", re.MULTILINE)
# A short run never reaches a logging boundary (logging_steps=10), so the
# per-step "loss" lines can be absent while the final "train_loss" is present.
LOSS = re.compile(r"'(?:train_)?loss':\s*([-0-9.eE+]+)")


def checkpoint_names(data_name: str, test_idx: int, llm: str = LLM) -> tuple[str, str]:
    """A's folder names, derived from the naming code in ``pretrain.py`` (protocol §5.3).

    Derived, never hardcoded: the caller verifies the folders exist afterwards.
    """
    llm_for_saving = llm.replace("/", "-")
    return (
        f"great{llm_for_saving}_checkpoint_{data_name}_{test_idx}",
        f"trained_base_{llm_for_saving}_{data_name}_{test_idx}",
    )


def _run(cmd: list[str], log_path: Path, cwd: Path) -> tuple[int, str]:
    """Run a command, tee its output to ``log_path``, and return (code, output)."""
    print(f"\n$ {' '.join(cmd)}\n", flush=True)
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    output = proc.stdout + proc.stderr
    log_path.write_text(output)
    tail = output.strip().splitlines()[-25:]
    print("\n".join(tail), flush=True)
    print(f"[exit {proc.returncode}] log: {log_path}", flush=True)
    return proc.returncode, output


def make_slice(card: Card, run_dir: Path, rows: int, seed: int = 0) -> Path:
    """A ``rows``-row slice of the prepared seed-0 training file (keeps SOURCE_LABEL)."""
    source = (
        runs_root() / card.name / "data" / f"s{seed}" / f"{card.name}_n{card.n_train}_s{seed}.csv"
    )
    if not source.exists():
        raise DataError(
            f"{source} is missing; run `python -m assoc.prepare_data --dataset {card.name}` first"
        )
    frame = pd.read_csv(source).head(rows)
    out_dir = run_dir / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"slice{rows}.csv"
    frame.to_csv(path, index=False)
    print(f"[slice] {len(frame)} rows, {len(frame.columns)} columns -> {path}", flush=True)
    return path


def check_offline_model() -> dict:
    """Load the backbone with the offline flags set (S81)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(LLM)
    model = AutoModelForCausalLM.from_pretrained(LLM)
    info = {
        "llm": LLM,
        "vocab_size": int(tokenizer.vocab_size),
        "parameters": int(sum(p.numel() for p in model.parameters())),
    }
    print(f"[offline] loaded {LLM}: {info['parameters']:,} parameters", flush=True)
    del model
    return info


def gpu_report() -> dict:
    import torch

    info = {
        "torch": torch.__version__,
        "cuda_available": bool(torch.cuda.is_available()),
        "cuda_version": torch.version.cuda,
        "device_count": int(torch.cuda.device_count()) if torch.cuda.is_available() else 0,
        "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    }
    for key, value in info.items():
        print(f"[gpu] {key}: {value}", flush=True)
    return info


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Tiny vanilla A+B run to check the environment.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--rows", type=int, default=50)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    run_dir = runs_root() / "env_check"
    if is_done(run_dir) and not args.force:
        print(f"[skip] {run_dir} already has DONE.")
        return 0

    seeded = seed_all(args.seed)
    recorder = RunRecorder(
        run_dir,
        card=card,
        config=vars(args) | {"llm": LLM, "label": "SMOKE"},
        seeds={"seed_all": seeded},
        force=True,
    )
    print("[versions]", package_versions(), flush=True)
    print("[slurm]", slurm_info(), flush=True)
    recorder.note("gpu", gpu_report())
    recorder.note("offline_model", check_offline_model())

    data_path = make_slice(card, run_dir, args.rows, seed=args.seed)
    recorder.add_input(data_path)
    data_name = data_path.stem
    logs = run_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)

    # ---- A: pretrain.py, unmodified -------------------------------------
    a_dir = run_dir / "A"
    code_a, log_a = _run(
        [
            sys.executable, str(REPO / "pretrain.py"),
            "--llm_name", LLM,
            "--efficient_finetuning", "",
            "--data_path", str(data_path),
            "--test_idx", str(args.seed),
            "--duration", "1",
            "--batch_size", "8",
            "--save_steps", "30000",
            "--split_label",
            "--N_aug", "0",
            "--checkpoint_dir", str(a_dir),
            "--synth_data_dir", str(a_dir / "synth"),
        ],
        logs / "pretrain.log",
        cwd=run_dir,
    )
    if code_a != 0:
        raise SystemExit(f"[FAIL] pretrain.py exited {code_a}; see {logs / 'pretrain.log'}")

    ckpt_name, base_name = checkpoint_names(data_name, args.seed)
    ckpt, base = a_dir / ckpt_name, a_dir / base_name
    present = sorted(p.name for p in a_dir.iterdir() if p.is_dir())
    if not ckpt.exists() or not base.exists():
        raise SystemExit(
            f"[FAIL] derived checkpoint names not found in {a_dir}.\n"
            f"  derived: {ckpt_name}, {base_name}\n  present: {present}"
        )
    print(f"[ok] A folders verified: {ckpt_name}, {base_name}", flush=True)

    # ---- B: DPOFeatureAndTarget.py, unmodified ---------------------------
    b_dir = run_dir / "B"
    code_b, log_b = _run(
        [
            sys.executable, str(REPO / "DPOFeatureAndTarget.py"),
            "--llm", LLM,
            "--data_path", str(data_path),
            "--test_idx", str(args.seed),
            "--checkpoint_path", str(ckpt),
            "--base_model_path", str(base),
            "--output_dir", str(b_dir / "model"),
            "--synth_data_dir", str(b_dir / "synth"),
            "--max_seq_len", "512",
            "--epochs", "1",
            "--dpo_data", "0",
            "--shuffle", "1",
            "--perturb_target_prob", "0.5",
            "--N_aug", "0",
        ],
        logs / "dpo.log",
        cwd=run_dir,
    )
    if code_b != 0:
        raise SystemExit(f"[FAIL] DPOFeatureAndTarget.py exited {code_b}; see {logs / 'dpo.log'}")

    # ---- the CLAUDE.md success rule --------------------------------------
    problems = []
    if not LOSS.search(log_b):
        problems.append("the DPO log shows no loss values (neither per-step 'loss' nor 'train_loss')")
    for name, log in (("pretrain.log", log_a), ("dpo.log", log_b)):
        hit = TRACEBACK.search(log)
        if hit:
            problems.append(f"{name} contains an error or traceback: {hit.group(0)!r}")
    outputs = {
        "A_checkpoint": ckpt,
        "A_base_model": base,
        "B_model": b_dir / "model",
    }
    for label, path in outputs.items():
        if not path.exists():
            problems.append(f"missing output {label}: {path}")
    for csv in sorted((a_dir / "synth").glob("*.csv")) + sorted((b_dir / "synth").glob("*.csv")):
        recorder.add_output(csv)
    for log_file in sorted(logs.glob("*.log")):
        recorder.add_output(log_file)

    losses = [float(m) for m in LOSS.findall(log_b)]
    synth_rows = {
        str(csv.relative_to(run_dir)): max(sum(1 for _ in open(csv)) - 1, 0)
        for csv in sorted(a_dir.glob("synth/*.csv")) + sorted(b_dir.glob("synth/*.csv"))
    }
    recorder.note(
        "checks",
        {
            "pretrain_exit": code_a,
            "dpo_exit": code_b,
            # A tiny run often parses no rows at all; be_great drops malformed rows
            # silently and returns fewer than n_samples without raising (audit §8.3 #8).
            "synth_rows": synth_rows,
            "dpo_loss_values": losses[:20],
            "dpo_loss_count": len(losses),
            "A_folders": {k: str(v) for k, v in outputs.items()},
            "problems": problems,
        },
    )
    if problems:
        print("[FAIL] " + "; ".join(problems), file=sys.stderr)
        return 1

    recorder.finish()
    print(f"\n[ok] env check passed. {len(losses)} logged loss values. Run folder: {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
