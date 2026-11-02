"""What the vanilla scripts are called and where their outputs land.

One place for the facts the new code needs about ``pretrain.py`` and
``DPOFeatureAndTarget.py``: the backbone (S31), the folder names A writes
(derived from the naming code in ``pretrain.py``, protocol §5.3), the protocol
§5.3 command lines, the §5.4 log checks, and the protocol §2.2 run layout.

Nothing here is dataset-specific: every path comes from the card (§13 G1).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from .cards import Card
from .paths import REPO, runs_root

LLM = "gpt2"                      # S31, already cached under ~/.cache/huggingface

# §5.4: the log must have no error or traceback, and B must log a loss.
TRACEBACK = re.compile(r"Traceback \(most recent call last\)|^\s*\w*Error:", re.MULTILINE)
# A short run never reaches a logging boundary (logging_steps=10), so the
# per-step "loss" lines can be absent while the final "train_loss" is present.
LOSS = re.compile(r"'(?:train_)?loss':\s*([-0-9.eE+]+)")
MARGINS = re.compile(r"'rewards/margins':\s*([-0-9.eE+]+)")
NAN_LOSS = re.compile(r"'(?:train_)?loss':\s*(?:nan|NaN|-?inf)")

STAGE_A = "A"
STAGE_B = "B"
SETTINGS = ("model", "default")


# ------------------------------------------------------ names the vanilla code builds
def checkpoint_names(data_name: str, test_idx: int, llm: str = LLM) -> tuple[str, str]:
    """A's two folder names, derived from the naming code in ``pretrain.py``.

    Derived, never hardcoded (protocol §5.3): the caller verifies afterwards
    that the folders really exist.
    """
    llm_for_saving = llm.replace("/", "-")
    return (
        f"great{llm_for_saving}_checkpoint_{data_name}_{test_idx}",
        f"trained_base_{llm_for_saving}_{data_name}_{test_idx}",
    )


# ------------------------------------------------------------------ run layout (§2.2)
def dataset_root(card: Card, *, smoke: bool = False) -> Path:
    base = runs_root() / card.name
    return base / "smoke" if smoke else base


def phase1_dir(card: Card, seed: int, *, smoke: bool = False) -> Path:
    return dataset_root(card, smoke=smoke) / "phase1" / f"s{int(seed)}"


def training_csv(card: Card, seed: int, *, smoke: bool = False) -> Path:
    """The seed's generator input, written by ``assoc.prepare_data`` (S08)."""
    seed = int(seed)
    data = dataset_root(card, smoke=smoke) / "data" / f"s{seed}"
    return data / f"{card.name}_n{card.n_train}_s{seed}.csv"


def stage_dir(card: Card, seed: int, stage: str, *, smoke: bool = False) -> Path:
    return phase1_dir(card, seed, smoke=smoke) / stage


def samples_dir(card: Card, seed: int, stage: str, setting: str, *, smoke: bool = False) -> Path:
    """Where one stage's sampled table lives. C is Phase 2, so it sits elsewhere (§2.2)."""
    if is_c_stage(stage):
        return c_samples_dir(card, seed, setting, smoke=smoke, name=stage)
    return phase1_dir(card, seed, smoke=smoke) / "samples" / f"{stage}_{setting}"


def scores_dir(card: Card, *, smoke: bool = False) -> Path:
    return dataset_root(card, smoke=smoke) / "phase1" / "scores"


# ------------------------------------------------------------ Phase 2 (§2.2, §10)
STAGE_C = "C"
POOL = "pool"
D1, D2, D3 = "D1", "D2", "D3"
PHASE2_TABLES = (D1, D2, D3, STAGE_C)


def phase2_dir(card: Card, seed: int, *, smoke: bool = False) -> Path:
    return dataset_root(card, smoke=smoke) / "phase2" / f"s{int(seed)}"


def phase2_table_dir(card: Card, seed: int, name: str, *, smoke: bool = False) -> Path:
    """One Phase-2 folder: ``pool``, ``D1``, ``D2``, ``D3`` or ``C`` (§2.2)."""
    return phase2_dir(card, seed, smoke=smoke) / name


def is_c_stage(stage: str) -> bool:
    """``C`` or a C variant ``C_<name>`` (e.g. ``C_top20``, user 2026-11-02).

    A variant is C trained with another Phase-2 config; it has its own folder
    beside ``C`` and the same layout inside it.
    """
    return stage == STAGE_C or stage.startswith(STAGE_C + "_")


def c_model_dir(card: Card, seed: int, *, smoke: bool = False, name: str = STAGE_C) -> Path:
    """Where C's (or a C variant's) trained model is saved, and what the sampler loads."""
    return phase2_table_dir(card, seed, name, smoke=smoke) / "model"


def c_samples_dir(card: Card, seed: int, setting: str, *, smoke: bool = False,
                  name: str = STAGE_C) -> Path:
    """C's (or a C variant's) two evaluation tables (§10.6 step 4)."""
    return phase2_table_dir(card, seed, name, smoke=smoke) / "samples" / setting


def model_dir_for(card: Card, seed: int, stage: str, *, smoke: bool = False,
                  llm: str = LLM) -> Path:
    """The folder the sampler loads ``.model`` from (protocol §6 step 2).

    A: the ``trained_base`` folder written by ``pretrain.py``. B: ``B/model``,
    the folder ``DPOPositiveTrainer.save_model()`` writes. Any other stage has
    to be given explicitly with ``--model-dir``.
    """
    stage_root = stage_dir(card, seed, stage, smoke=smoke)
    if stage == STAGE_A:
        data_name = training_csv(card, seed, smoke=smoke).stem
        return stage_root / checkpoint_names(data_name, int(seed), llm)[1]
    if stage == STAGE_B:
        return stage_root / "model"
    if is_c_stage(stage):
        return c_model_dir(card, seed, smoke=smoke, name=stage)
    raise ValueError(f"no default model folder for stage {stage!r}; pass --model-dir")


# ------------------------------------------------------------ command lines (§5.3)
def pretrain_command(
    card: Card,
    seed: int,
    *,
    data_path: Path,
    checkpoint_dir: Path,
    epochs: int,
    batch_size: int,
    n_aug: int,
    python: str | None = None,
) -> list[str]:
    """Protocol §5.3's A command, with the §5.2 flags."""
    return [
        python or sys.executable, str(REPO / "pretrain.py"),
        "--llm_name", LLM,
        "--efficient_finetuning", "",
        "--data_path", str(data_path),
        "--test_idx", str(int(seed)),
        "--duration", str(int(epochs)),
        "--batch_size", str(int(batch_size)),
        "--save_steps", "30000",
        "--split_label",
        "--shuffle_data",
        "--N_aug", str(int(n_aug)),
        "--checkpoint_dir", str(checkpoint_dir),
        "--synth_data_dir", str(checkpoint_dir / "synth"),
        "--seed", str(int(seed)),
        "--skip_final_sample",
    ]


def dpo_command(
    card: Card,
    seed: int,
    *,
    data_path: Path,
    checkpoint_path: Path,
    base_model_path: Path,
    output_dir: Path,
    synth_data_dir: Path,
    epochs: int,
    batch_size: int | None,
    learning_rate: float | None,
    n_aug: int,
    gradient_accumulation_steps: int | None = None,
    python: str | None = None,
) -> list[str]:
    """Protocol §5.3's B command, with the §5.2 flags.

    ``batch_size`` and ``learning_rate`` are left out when ``None``, which is
    the optional B_lib variant (S38): the library defaults then apply.
    """
    cmd = [
        python or sys.executable, str(REPO / "DPOFeatureAndTarget.py"),
        "--llm", LLM,
        "--data_path", str(data_path),
        "--test_idx", str(int(seed)),
        "--checkpoint_path", str(checkpoint_path),
        "--base_model_path", str(base_model_path),
        "--output_dir", str(output_dir),
        "--synth_data_dir", str(synth_data_dir),
        "--max_seq_len", "512",
        "--epochs", str(int(epochs)),
        "--dpo_data", "0",
        "--shuffle", "1",
        "--perturb_target_prob", "0.5",
        "--N_aug", str(int(n_aug)),
        "--seed", str(int(seed)),
    ]
    if learning_rate is not None:
        cmd += ["--learning_rate", repr(float(learning_rate))]
    if batch_size is not None:
        cmd += ["--batch_size", str(int(batch_size))]
    if gradient_accumulation_steps is not None:
        cmd += ["--gradient_accumulation_steps", str(int(gradient_accumulation_steps))]
    cmd += [
        "--save_strategy", "no",
        "--pair_split_seed", str(int(seed)),
        "--skip_final_sample",
        # The degenerate-perturbation guard (protocol §5.2, status.md §4.3,
        # decided by the user on 2026-10-13 as Q14 option (a)). Without it the
        # pair builder raises on a column that offers no other value, which is
        # every Adult seed; the flag is recorded in every command line, and the
        # run's manifest keeps the count of firings.
        "--allow_degenerate_perturbation",
        # The ", " junction (protocol §5.2, status.md §2.12, decided by the
        # user on 2026-10-25 as Q16). Without it the pair builder joins prompt
        # and completion with nothing between them (audit quirk #1), which
        # teaches B to omit GReaT's separator: on Adult seed 0 that cost four
        # rows in five to parse failures and stopped Gate 2 at its precondition.
        "--join_with_separator",
    ]
    return cmd


def run_logged(cmd: list[str], log_path: Path, cwd: Path, *, tail: int = 25) -> tuple[int, str]:
    """Run a command, tee its output to ``log_path``, return ``(code, output)``."""
    print(f"\n$ {' '.join(cmd)}\n", flush=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    output = proc.stdout + proc.stderr
    log_path.write_text(output)
    print("\n".join(output.strip().splitlines()[-tail:]), flush=True)
    print(f"[exit {proc.returncode}] log: {log_path}", flush=True)
    return proc.returncode, output


def log_problems(log: str, name: str, *, require_loss: bool = False) -> list[str]:
    """Protocol §5.4's log checks on one captured log."""
    problems: list[str] = []
    hit = TRACEBACK.search(log)
    if hit:
        problems.append(f"{name} contains an error or traceback: {hit.group(0)!r}")
    if NAN_LOSS.search(log):
        problems.append(f"{name} contains a NaN or infinite loss")
    if require_loss and not LOSS.search(log):
        problems.append(f"{name} shows no loss values (neither per-step 'loss' nor 'train_loss')")
    return problems


PERTURBATION = re.compile(r"^PERTURBATION_STATS: (\{.*\})$", re.MULTILINE)


def perturbation_stats(log: str) -> dict | None:
    """The pair builder's own counters, printed once per B run (§5.2 guard)."""
    hit = PERTURBATION.search(log)
    if not hit:
        return None
    try:
        return json.loads(hit.group(1))
    except ValueError:
        return None


def loss_values(log: str) -> list[float]:
    return [float(m) for m in LOSS.findall(log)]


def margin_values(log: str) -> list[float]:
    return [float(m) for m in MARGINS.findall(log)]
