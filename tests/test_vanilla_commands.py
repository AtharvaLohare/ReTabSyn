"""The §5.3 command lines, the derived folder names and the §5.4 log checks."""
from __future__ import annotations

from pathlib import Path

import pytest

from assoc import train as train_mod
from assoc.cards import load_card
from assoc.vanilla import (
    LLM,
    checkpoint_names,
    dpo_command,
    log_problems,
    loss_values,
    margin_values,
    model_dir_for,
    pretrain_command,
    samples_dir,
    training_csv,
)

DATASET = "adult"          # the reference dataset (S01); not a column or a value
SEED = 1


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


def options(command: list[str]) -> dict[str, str | bool]:
    """Flags and their values, as the vanilla scripts would parse them."""
    out: dict[str, str | bool] = {}
    i = 0
    while i < len(command):
        token = command[i]
        if token.startswith("--"):
            if i + 1 < len(command) and not command[i + 1].startswith("--"):
                out[token] = command[i + 1]
                i += 2
                continue
            out[token] = True
        i += 1
    return out


# ------------------------------------------------------------- derived names
def test_checkpoint_names_follow_the_pretrain_naming_code():
    checkpoint, base = checkpoint_names("rows_n1000_s1", 1)
    assert checkpoint == "greatgpt2_checkpoint_rows_n1000_s1_1"
    assert base == "trained_base_gpt2_rows_n1000_s1_1"


def test_a_slash_in_the_backbone_name_is_replaced():
    checkpoint, base = checkpoint_names("rows", 0, "distil/gpt2")
    assert checkpoint.startswith("greatdistil-gpt2_checkpoint_")
    assert base.startswith("trained_base_distil-gpt2_")


def test_model_dir_for_a_is_the_trained_base_folder(card):
    folder = model_dir_for(card, SEED, "A")
    assert folder.name == checkpoint_names(training_csv(card, SEED).stem, SEED)[1]
    assert folder.parent.name == "A"


def test_model_dir_for_b_is_the_saved_model(card):
    assert model_dir_for(card, SEED, "B").parts[-2:] == ("B", "model")


def test_an_unknown_stage_has_no_default_model_folder(card):
    with pytest.raises(ValueError):
        model_dir_for(card, SEED, "Z")


def test_samples_dir_follows_the_run_layout(card):
    folder = samples_dir(card, SEED, "A", "model")
    assert folder.parts[-3:] == (f"s{SEED}", "samples", "A_model")


# -------------------------------------------------------------- A's command
def test_pretrain_command_is_protocol_5_3(card, tmp_path):
    command = pretrain_command(
        card, SEED,
        data_path=Path("/data/rows.csv"), checkpoint_dir=tmp_path,
        epochs=train_mod.A_EPOCHS, batch_size=train_mod.A_BATCH_SIZE, n_aug=train_mod.N_AUG,
    )
    assert command[1].endswith("pretrain.py")
    got = options(command)
    assert got["--llm_name"] == LLM
    assert got["--efficient_finetuning"] == ""
    assert got["--data_path"] == "/data/rows.csv"
    assert got["--test_idx"] == str(SEED)
    assert got["--duration"] == "50"                 # S32
    assert got["--batch_size"] == "64"               # S32
    assert got["--save_steps"] == "30000"
    assert got["--split_label"] is True
    assert got["--shuffle_data"] is True
    assert got["--N_aug"] == "-114514"               # S33
    assert got["--seed"] == str(SEED)                # S35
    assert got["--skip_final_sample"] is True
    assert got["--checkpoint_dir"] == str(tmp_path)


def test_pretrain_command_passes_no_other_flag(card, tmp_path):
    command = pretrain_command(
        card, SEED, data_path=Path("rows.csv"), checkpoint_dir=tmp_path,
        epochs=1, batch_size=8, n_aug=0,
    )
    assert set(options(command)) == {
        "--llm_name", "--efficient_finetuning", "--data_path", "--test_idx", "--duration",
        "--batch_size", "--save_steps", "--split_label", "--shuffle_data", "--N_aug",
        "--checkpoint_dir", "--synth_data_dir", "--seed", "--skip_final_sample",
    }


# -------------------------------------------------------------- B's command
def _b_command(card, tmp_path, **overrides):
    kwargs = dict(
        data_path=Path("/data/rows.csv"),
        checkpoint_path=tmp_path / "ckpt",
        base_model_path=tmp_path / "base",
        output_dir=tmp_path / "model",
        synth_data_dir=tmp_path / "synth",
        epochs=train_mod.B_EPOCHS,
        batch_size=train_mod.B_BATCH_SIZE,
        learning_rate=train_mod.B_LEARNING_RATE,
        n_aug=train_mod.N_AUG,
        gradient_accumulation_steps=train_mod.B_GRAD_ACCUM,
    )
    kwargs.update(overrides)
    return dpo_command(card, SEED, **kwargs)


def test_dpo_command_is_protocol_5_3(card, tmp_path):
    command = _b_command(card, tmp_path)
    assert command[1].endswith("DPOFeatureAndTarget.py")
    got = options(command)
    assert got["--llm"] == LLM
    assert got["--max_seq_len"] == "512"             # S34, required but unused
    assert got["--epochs"] == "3"                    # S34
    assert got["--dpo_data"] == "0"                  # S34, quirk #10
    assert got["--shuffle"] == "1"                   # S34
    assert got["--perturb_target_prob"] == "0.5"     # S34
    assert got["--N_aug"] == "-114514"               # S33
    assert got["--seed"] == str(SEED)                # S35
    assert got["--learning_rate"] == "0.0001"        # S34
    # S34's effective batch is 64, run as 32 x 2 accumulation steps (Q15,
    # the user's conditional approval of 2026-10-13; status.md §4.3).
    assert got["--batch_size"] == "32"
    assert got["--gradient_accumulation_steps"] == "2"
    assert int(got["--batch_size"]) * int(got["--gradient_accumulation_steps"]) == 64
    assert got["--save_strategy"] == "no"            # S36
    assert got["--pair_split_seed"] == str(SEED)     # S37
    assert got["--skip_final_sample"] is True
    assert "--beta" not in got                       # beta 0.1 is the script's default
    assert "--lambda_reg" not in got                 # 0.1 is the script's default


def test_b_lib_leaves_the_learning_rate_and_batch_size_unset(card, tmp_path):
    """S38: B_lib takes the library values 1e-6 and 8, so the flags are absent."""
    command = _b_command(card, tmp_path, batch_size=None, learning_rate=None)
    got = options(command)
    assert "--learning_rate" not in got
    assert "--batch_size" not in got
    assert got["--save_strategy"] == "no"


def test_the_learning_rate_is_written_without_losing_precision(card, tmp_path):
    command = _b_command(card, tmp_path, learning_rate=1e-6)
    assert options(command)["--learning_rate"] == "1e-06"
    assert float(options(command)["--learning_rate"]) == 1e-6


# -------------------------------------------------------------- §5.4 checks
def test_a_clean_log_has_no_problem():
    log = "{'loss': 1.2}\n{'loss': 0.8}\n{'rewards/margins': 0.1}\n"
    assert log_problems(log, "dpo.log", require_loss=True) == []


def test_a_traceback_is_a_problem():
    log = "Traceback (most recent call last):\n  File x\nValueError: boom\n"
    problems = log_problems(log, "dpo.log")
    assert any("traceback" in p for p in problems)


def test_a_nan_loss_is_a_problem():
    problems = log_problems("{'loss': nan}\n", "dpo.log", require_loss=True)
    assert any("NaN" in p for p in problems)


def test_a_missing_loss_is_a_problem_only_when_required():
    assert log_problems("nothing here\n", "pretrain.log") == []
    assert log_problems("nothing here\n", "dpo.log", require_loss=True)


def test_loss_and_margin_values_are_parsed():
    log = (
        "{'loss': 1.5, 'rewards/margins': -0.2}\n"
        "{'loss': 0.5, 'rewards/margins': 0.4}\n"
        "{'train_loss': 0.9}\n"
    )
    assert loss_values(log) == [1.5, 0.5, 0.9]
    assert margin_values(log) == [-0.2, 0.4]


# ---------------------------------------------------- the binding settings
def test_the_training_settings_are_the_protocol_values():
    assert (train_mod.A_EPOCHS, train_mod.A_BATCH_SIZE) == (50, 64)          # S32
    assert train_mod.B_EPOCHS == 3                                           # S34
    assert train_mod.B_BATCH_SIZE * train_mod.B_GRAD_ACCUM == 64             # S34, as 32 x 2
    assert train_mod.B_LEARNING_RATE == 1e-4                                 # S34
    assert train_mod.N_AUG == -114514                                        # S33
