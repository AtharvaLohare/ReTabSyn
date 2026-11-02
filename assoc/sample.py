"""One sampler for A, B, C and the pools (protocol §6).

    python -m assoc.sample --dataset <d> --seed <s> --stage A --setting model --n 10000

The six steps of protocol §6, in order:

1. rebuild the SMOTE-augmented training frame exactly as the vanilla scripts do
   and hash it order-invariantly (``assoc/augment.py``);
2. rebuild GReaT the way ``DPOFeatureAndTarget.py`` does, and compute S42's
   ``max_length``; stop if it exceeds GPT-2's 1,024 tokens (S46);
3. apply the sampling setting (S40) and log the effective generation config;
4. run our own seeded loop (S45), mirroring be_great 0.0.9 ``_legacy_sample``;
5. parse with the strict parser and record each row's column order;
6. stop at exactly n valid rows and write ``samples.csv``, ``order.csv``,
   ``sample_stats.json``, the manifest and ``DONE``.

``be_great`` is never modified: step 4 calls the same pieces it calls.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

from .augment import (
    DYNAMIC_N_AUG,
    GPT2_CONTEXT,
    augmented_frame,
    frame_fingerprint,
    integer_columns,
    n_aug_for,
    token_report,
    vanilla_training_frame,
)
from .cards import Card, load_card
from .data import DataError
from .runs import RunRecorder, is_done, seed_all, write_json
from .vanilla import LLM, model_dir_for, samples_dir, training_csv

# S40: the two sampling settings.
SETTING_VALUES = {
    "model": {"temperature": 1.0, "top_k": 0, "top_p": 1.0},
    "default": {"temperature": 0.7, "top_k": 50, "top_p": 1.0},
}
GENERATION_BATCH = 100            # S43: sequences per generate() call
PAD_TOKEN_ID = 50256              # be_great 0.0.9 _legacy_sample
DEFAULT_ROWS = 10_000             # S44
FIELD_SEPARATOR = ","
VALUE_SEPARATOR = " is "
NONE_TEXT = "None"
INT64_MIN, INT64_MAX = -(2 ** 63), 2 ** 63 - 1   # samples.csv's integer columns are int64                # stricter than be_great: "None" is a parse failure

# S45: a fixed integer per (data seed, stage, setting), recorded in the manifest.
SAMPLING_SEED_BASE = 7000
STAGE_SEED_OFFSET = {"A": 0, "B": 100, "Blib": 200, "C": 300}
SETTING_SEED_OFFSET = {"model": 0, "default": 10}

FAILURE_REASONS = ("none_value", "missing_columns", "numeric_unparsable")
FAILURE_EXAMPLES = 3              # kept per reason, so a failure can be read, not guessed
FAILURE_EXAMPLE_CHARS = 400


class SampleError(RuntimeError):
    """Sampling cannot run as the protocol specifies."""


# --------------------------------------------------------------------- seeds
def stage_offset(stage: str) -> int:
    """Fixed offset per stage; an unlisted stage gets a stable derived one."""
    if stage in STAGE_SEED_OFFSET:
        return STAGE_SEED_OFFSET[stage]
    digest = hashlib.sha256(stage.encode("utf-8")).hexdigest()
    return 400 + int(digest[:4], 16) % 400


def sampling_seed(data_seed: int, stage: str, setting: str) -> int:
    """S45."""
    return (
        SAMPLING_SEED_BASE
        + 1000 * int(data_seed)
        + stage_offset(stage)
        + SETTING_SEED_OFFSET[setting]
    )


# -------------------------------------------------------------------- parsing
def parse_text(text: str, columns: Sequence[str], numeric: Iterable[str]) -> tuple[dict, list, str | None]:
    """The strict parser of protocol §6 step 5.

    Returns ``(record, order, failure_reason)``; ``failure_reason`` is ``None``
    for a valid row. The field splitting mirrors be_great's
    ``_convert_text_to_tabular_data`` (split on ``,`` then on ``" is "``, first
    occurrence of each known column wins); the acceptance rule is stricter: a
    row is valid only when every card column is present, no value is the text
    ``"None"``, and every numeric column parses as a finite number.
    """
    known = set(columns)
    numeric = set(numeric)
    record: dict[str, str] = {}
    order: list[str] = []
    for field in str(text).split(FIELD_SEPARATOR):
        parts = field.strip().split(VALUE_SEPARATOR)
        if len(parts) >= 2 and parts[0] in known and parts[0] not in record:
            record[parts[0]] = parts[1]
            order.append(parts[0])

    if any(value == NONE_TEXT for value in record.values()):
        return record, order, "none_value"
    if len(record) != len(known):
        return record, order, "missing_columns"
    for col in numeric:
        # Accept exactly what `pd.to_numeric` -- the typing of samples.csv in
        # `typed_frame` -- accepts, and only finite values. `float()` is laxer: it
        # reads "8_9" as 89 (digit separators), "4E2106" and "1e400" as inf and
        # "nan" as NaN, none of which a column of a real table holds. Count them
        # where they belong rather than accept a row the frame cannot be built from.
        # |x| >= 2**63 fits no int64 column: as one value pd.to_numeric reads a
        # 30-digit integer as a float, but a column holding it raises (job 43980),
        # and a value between the int64 and uint64 limits would wrap negative in
        # `typed_frame`. No table sampled before this check holds |x| >= 1e15.
        value = pd.to_numeric(record[col], errors="coerce")
        if value is None or not math.isfinite(float(value)) or not _fits_int64(value):
            return record, order, "numeric_unparsable"
    return record, order, None


def _fits_int64(value) -> bool:
    """Exact for integers (int64's maximum is not exact as a float), by magnitude otherwise."""
    if isinstance(value, (int, np.integer)):
        return INT64_MIN <= int(value) <= INT64_MAX
    return abs(float(value)) < 2.0 ** 63


def typed_frame(records: list[dict], card: Card) -> pd.DataFrame:
    """``samples.csv``: the card's column order, numeric columns typed (S17)."""
    df = pd.DataFrame(records, columns=card.columns)
    for col in card.numeric:
        values = pd.to_numeric(df[col], errors="raise")
        whole = bool(len(values)) and bool((values % 1 == 0).all())
        if whole and values.dtype.kind == "f":
            # A float column cast to int64 wraps at 2**63 instead of raising.
            whole = bool((values.abs() < 2.0 ** 63).all())
        df[col] = values.astype("int64") if whole else values.astype("float64")
    return df


def order_frame(orders: list[list[str]], card: Card) -> pd.DataFrame:
    """``order.csv``: the column each row was written in, position by position."""
    width = len(card.columns)
    names = [f"pos_{i}" for i in range(width)]
    return pd.DataFrame([o[:width] for o in orders], columns=names)


# ------------------------------------------------------------------- the model
def build_model(model_dir: Path, augmented: pd.DataFrame, *, llm: str = LLM, device: str = "cuda"):
    """Protocol §6 step 2, mirroring ``DPOFeatureAndTarget.py``. ``be_great`` is untouched."""
    from be_great import GReaT
    from transformers import AutoModelForCausalLM

    great = GReaT(llm=llm)
    great.model = AutoModelForCausalLM.from_pretrained(str(model_dir))
    great._update_column_information(augmented)
    great._update_conditional_information(augmented, augmented.columns[0])
    great.model.to(device)
    great.model.eval()
    return great


def apply_setting(great, setting: str) -> dict:
    """Protocol §6 step 3 (S40). Returns the effective generation config."""
    values = SETTING_VALUES[setting]
    config = great.model.generation_config
    config.do_sample = True
    config.temperature = values["temperature"]
    config.top_k = values["top_k"]
    config.top_p = values["top_p"]
    return {
        "setting": setting,
        "requested": dict(values),
        "do_sample": bool(config.do_sample),
        "temperature": float(config.temperature),
        "top_k": int(config.top_k),
        "top_p": float(config.top_p),
        "pad_token_id": PAD_TOKEN_ID,
        "num_beams": int(getattr(config, "num_beams", 1) or 1),
    }


def start_sampler(great):
    """be_great's own start sampler for the first column (protocol §6 step 4, S41).

    ``_legacy_sample`` builds it once, outside the loop, and so does this
    sampler: the start values come from the augmented frame's distribution of
    the first column, through ``_update_conditional_information``.
    """
    return great._get_start_sampler("", None)


def generate_texts(great, start, n_sequences: int, max_length: int, temperature: float,
                   device: str) -> list[str]:
    """One ``generate`` call, exactly as be_great 0.0.9 ``_legacy_sample`` makes it."""
    import torch
    from be_great.great_utils import _convert_tokens_to_text

    start_tokens = torch.tensor(start.get_start_tokens(n_sequences)).to(device)
    tokens = great.model.generate(
        input_ids=start_tokens,
        max_length=max_length,
        do_sample=True,
        temperature=temperature,
        pad_token_id=PAD_TOKEN_ID,
    )
    return _convert_tokens_to_text(tokens, great.tokenizer)


# -------------------------------------------------------------------- the loop
def sample_rows(
    great,
    card: Card,
    *,
    n_rows: int,
    max_length: int,
    temperature: float,
    device: str,
    batch: int = GENERATION_BATCH,
    max_batches: int | None = None,
    allow_short: bool = False,
    progress_every: int = 10,
) -> dict:
    """Protocol §6 steps 4-5: our own loop, counting every sequence."""
    records: list[dict] = []
    orders: list[list[str]] = []
    failures: Counter = Counter()
    examples: dict[str, list[str]] = {reason: [] for reason in FAILURE_REASONS}
    sequences = 0
    batches = 0
    if max_batches is None:
        max_batches = max(50, 50 * math.ceil(n_rows / batch))
    start = start_sampler(great)

    while len(records) < n_rows and batches < max_batches:
        texts = generate_texts(great, start, batch, max_length, temperature, device)
        batches += 1
        sequences += len(texts)
        for text in texts:
            if len(records) >= n_rows:
                break                       # stop at exactly n valid rows
            record, order, reason = parse_text(text, card.columns, card.numeric)
            if reason is None:
                records.append({c: record[c] for c in card.columns})
                orders.append(order)
            else:
                failures[reason] += 1
                if len(examples[reason]) < FAILURE_EXAMPLES:
                    examples[reason].append(text[:FAILURE_EXAMPLE_CHARS])
        if batches % progress_every == 0 or len(records) >= n_rows:
            print(
                f"[sample] batch {batches}: {len(records)}/{n_rows} valid rows, "
                f"{sequences} sequences, failures {dict(failures)}",
                flush=True,
            )

    short = len(records) < n_rows
    if short and not allow_short:
        raise SampleError(
            f"only {len(records)} of {n_rows} valid rows after {sequences} sequences "
            f"({batches} batches); failures {dict(failures)}"
        )
    parsed = len(records)
    attempted = parsed + sum(failures.values())
    return {
        "rows": records,
        "orders": orders,
        "stats": {
            "sequences_generated": sequences,
            "batches": batches,
            "max_batches": max_batches,
            "valid_rows": parsed,
            "requested_rows": n_rows,
            "short": short,
            "failures": {reason: int(failures.get(reason, 0)) for reason in FAILURE_REASONS},
            "failure_examples": {k: v for k, v in examples.items() if v},
            "failures_total": int(sum(failures.values())),
            "parse_failure_rate": (
                float(sum(failures.values()) / attempted) if attempted else float("nan")
            ),
        },
    }


# ------------------------------------------------------------------ entry point
def run(
    card: Card,
    seed: int,
    *,
    stage: str,
    setting: str,
    n_rows: int = DEFAULT_ROWS,
    model_dir: Path | None = None,
    train_csv: Path | None = None,
    out_dir: Path | None = None,
    n_aug: int | None = None,
    sampling_seed_value: int | None = None,
    device: str = "cuda",
    smoke: bool = False,
    force: bool = False,
    max_batches: int | None = None,
    allow_short: bool = False,
    expect_frame_hash: str | None = None,
    llm: str = LLM,
    label: str | None = None,
) -> dict:
    """Sample one table and write protocol §6 step 6's outputs."""
    if n_aug is None:
        n_aug = card.n_aug                       # S33, from the card
    if setting not in SETTING_VALUES:
        raise SampleError(f"unknown setting {setting!r}; expected one of {sorted(SETTING_VALUES)}")
    if not card.is_confirmed and not smoke:
        raise DataError(
            f"card {card.path} has status {card.status}; a DRAFT card is for profiling and "
            f"smoke tests only (§13 G10). Re-run with --smoke, or confirm the card."
        )

    seed = int(seed)
    train_path = Path(train_csv) if train_csv else training_csv(card, seed, smoke=smoke)
    if not train_path.exists():
        raise DataError(
            f"no training rows at {train_path}; run "
            f"`python -m assoc.prepare_data --dataset {card.name}` first"
        )
    model_path = Path(model_dir) if model_dir else model_dir_for(card, seed, stage, smoke=smoke, llm=llm)
    if not Path(model_path).exists():
        raise DataError(f"no model folder at {model_path}")
    run_dir = Path(out_dir) if out_dir else samples_dir(card, seed, stage, setting, smoke=smoke)
    if is_done(run_dir) and not force:
        print(f"[skip] {run_dir} already has DONE; nothing recomputed (CLAUDE.md).")
        return json.loads((run_dir / "sample_stats.json").read_text())

    seed_value = int(sampling_seed_value) if sampling_seed_value is not None else sampling_seed(
        seed, stage, setting
    )

    # -- step 1: the augmented frame and its order-invariant hash -------------
    train = vanilla_training_frame(train_path)
    augmented, synthetic = augmented_frame(train, seed, n_aug)
    frame_hash = frame_fingerprint(augmented)
    print(
        f"[frame] {len(train)} training + {len(synthetic)} SMOTE rows "
        f"(n_aug={n_aug_for(len(train), n_aug)}), sha256 {frame_hash}",
        flush=True,
    )
    if expect_frame_hash and expect_frame_hash != frame_hash:
        raise SampleError(
            f"augmented-frame hash mismatch:\n  expected: {expect_frame_hash}\n  rebuilt:  {frame_hash}"
        )

    # -- step 2: the model and S42/S46 ---------------------------------------
    tokens = token_report(augmented)
    max_length = int(tokens["max_length"])
    print(
        f"[tokens] longest serialized row {tokens['longest_row_tokens']} tokens, "
        f"max_length {max_length} (S42), GPT-2 context {GPT2_CONTEXT}",
        flush=True,
    )
    if max_length > GPT2_CONTEXT:
        raise SampleError(
            f"S46: max_length {max_length} exceeds GPT-2's {GPT2_CONTEXT}-token context. "
            f"Stop and ask before any GPU job."
        )

    seeded = seed_all(seed_value)
    recorder = RunRecorder(
        run_dir,
        card=card,
        config={
            "stage": stage,
            "setting": setting,
            "data_seed": seed,
            "n_rows": int(n_rows),
            "n_aug": int(n_aug),
            "llm": llm,
            "device": device,
            "model_dir": str(model_path),
            "train_csv": str(train_path),
            "smoke": smoke,
            "allow_short": allow_short,
            "label": label or ("SMOKE" if smoke else "ACTUAL (sampling)"),
        },
        seeds={"seed_all": seeded, "sampling_seed": seed_value, "data_seed": seed},
        force=True,
    )
    recorder.add_input(train_path)

    great = build_model(model_path, augmented, llm=llm, device=device)
    generation = apply_setting(great, setting)
    print(f"[generation] {json.dumps(generation, sort_keys=True)}", flush=True)

    # -- steps 4-5: the loop and the strict parser ---------------------------
    result = sample_rows(
        great,
        card,
        n_rows=int(n_rows),
        max_length=max_length,
        temperature=generation["temperature"],
        device=device,
        max_batches=max_batches,
        allow_short=allow_short,
    )

    # -- step 6: outputs -----------------------------------------------------
    samples = typed_frame(result["rows"], card)
    orders = order_frame(result["orders"], card)
    samples_path = run_dir / "samples.csv"
    order_path = run_dir / "order.csv"
    samples.to_csv(samples_path, index=False)
    orders.to_csv(order_path, index=False)

    stats = {
        "dataset": card.name,
        "seed": seed,
        "stage": stage,
        "setting": setting,
        "label": label or ("SMOKE" if smoke else "ACTUAL (sampling)"),
        "sampling_seed": seed_value,
        "generation_config": generation,
        "max_length": max_length,
        "tokens": tokens,
        "generation_batch": GENERATION_BATCH,
        "augmented_frame": {
            "n_aug": int(n_aug),
            "n_aug_resolved": int(n_aug_for(len(train), n_aug)),
            "rows": int(len(augmented)),
            "integer_columns": integer_columns(train),
            "sha256": frame_hash,
            "expected_sha256": expect_frame_hash,
        },
        "model_dir": str(model_path),
        **result["stats"],
    }
    write_json(run_dir / "sample_stats.json", stats)

    recorder.add_output(samples_path, rows=len(samples))
    recorder.add_output(order_path, rows=len(orders))
    recorder.add_output(run_dir / "sample_stats.json", rows=None)
    recorder.note("sampling", stats)
    recorder.finish()
    print(
        f"[ok] {card.name} s{seed} {stage}/{setting}: {len(samples)} rows, "
        f"parse-failure rate {stats['parse_failure_rate']:.4f} -> {run_dir}",
        flush=True,
    )
    return stats


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Sample one table from a trained model (protocol §6).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, required=True, help="the data seed s")
    parser.add_argument("--stage", default="B", help="A, B, Blib or C (any name with --model-dir)")
    parser.add_argument("--setting", default="model", choices=sorted(SETTING_VALUES))
    parser.add_argument("--n", type=int, default=DEFAULT_ROWS, dest="n_rows")
    parser.add_argument("--model-dir", default=None)
    parser.add_argument("--train-csv", default=None)
    parser.add_argument("--out", default=None, dest="out_dir")
    parser.add_argument("--n-aug", type=int, default=None, help="default: the card's split.n_aug")
    parser.add_argument("--sampling-seed", type=int, default=None)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--max-batches", type=int, default=None)
    parser.add_argument("--allow-short", action="store_true",
                        help="write what was sampled instead of failing (checks and smokes only)")
    parser.add_argument("--expect-frame-hash", default=None)
    parser.add_argument("--label", default=None)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        run(
            card,
            args.seed,
            stage=args.stage,
            setting=args.setting,
            n_rows=args.n_rows,
            model_dir=args.model_dir,
            train_csv=args.train_csv,
            out_dir=args.out_dir,
            n_aug=args.n_aug,
            sampling_seed_value=args.sampling_seed,
            device=args.device,
            smoke=args.smoke,
            force=args.force,
            max_batches=args.max_batches,
            allow_short=args.allow_short,
            expect_frame_hash=args.expect_frame_hash,
            label=args.label,
        )
    except (SampleError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
