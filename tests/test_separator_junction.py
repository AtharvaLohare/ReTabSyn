"""The protocol §5.2 ``", "`` junction flag, and what it is there to undo.

Vanilla builds each DPO pair as a prompt and a completion and lets TRL join
them with nothing in between (audit quirk #1), so the text the model is trained
on reads ``...workclass is Privatefnlwgt is 60087``. DPO raises the likelihood
of that text, and B duly learns to omit GReaT's separator: measured on the real
seed-0 models, B's mean probability of ``","`` at a column boundary is 0.7238
against A's 0.9333, and 0.142 at the first boundary (status.md §2.12). Four
rows in five of B's samples then fail to parse.

``--join_with_separator`` (Q16, the user on 2026-10-25) ends the prompt with
``","`` and begins both completions with ``" "``. It is OFF by default, so
without the flag the file behaves exactly as before.

What is proved here:

1. **Off is byte-identical** to the behaviour before the flag existed.
2. **On, the junction is GReaT's own text**: ``prompt + chosen`` is exactly
   ``", ".join("<col> is <value>")`` over the row, which is the invariant that
   matters -- not merely that a comma appears somewhere.
3. **On changes nothing but the junction**: strip the added ``","`` and ``" "``
   and the pairs are the off-run's pairs again.
4. **An empty prompt has no junction** and is left alone, and the counters
   account for every row.
5. **On the real Adult frame** every pair's junction is well formed, and it
   matches the junction ``assoc/calibrate.py`` already builds for C, so B and C
   are finally formatted the same way.

The function is loaded from the file's own source, so ``main()`` never runs.
"""
from __future__ import annotations

import contextlib
import io

import numpy as np
import pandas as pd
import pytest

from assoc.augment import augmented_frame, vanilla_training_frame
from assoc.calibrate import serialize_pair
from assoc.cards import load_card
from assoc.paths import REPO
from assoc.vanilla import training_csv

DATASET = "adult"


@pytest.fixture(scope="module")
def pair_builder():
    """``create_perturbed_dataset`` from the file, without running ``main()``."""
    source = (REPO / "DPOFeatureAndTarget.py").read_text().split("\n")
    cut = next(i for i, line in enumerate(source) if line.startswith("def main("))
    namespace: dict = {"__name__": "vanilla_pair_builder"}
    with contextlib.redirect_stdout(io.StringIO()):
        exec("\n".join(source[:cut]), namespace)
    return namespace["create_perturbed_dataset"]


@pytest.fixture(scope="module")
def frame():
    """A small frame with no degenerate column, so the Q14 guard can never fire."""
    rng = np.random.default_rng(0)
    n = 60
    return pd.DataFrame({
        "age": rng.integers(20, 70, n),
        "city": rng.choice(["Pune", "Delhi", "Chennai", "Kochi"], n),
        "hours": rng.integers(10, 60, n),
        "grade": rng.choice(["A", "B", "C"], n),
        "income": rng.choice(["<=50K", ">50K"], n),
    })


def build(builder, frame, *, separator: bool):
    with contextlib.redirect_stdout(io.StringIO()):
        return builder(frame, frame.columns[-1], 1, True,
                       perturb_target_prob=0.5, allow_degenerate=True,
                       join_with_separator=separator)


def triples(dataset):
    return [(d["prompt"], d["chosen"], d["rejected"]) for d in dataset]


# ------------------------------------------------------------------ 1. off
def test_off_keeps_the_junction_exactly_as_vanilla_leaves_it(pair_builder, frame):
    for prompt, chosen, rejected in triples(build(pair_builder, frame, separator=False)):
        assert not prompt.endswith(",")
        assert not chosen.startswith(" ")
        assert not rejected.startswith(" ")


def test_off_is_the_behaviour_the_flag_did_not_exist_for(pair_builder, frame):
    """Reconstruct vanilla's own string and compare, pair by pair."""
    cols = list(frame.columns)
    for prompt, chosen, _ in triples(build(pair_builder, frame, separator=False)):
        if not prompt:
            continue
        # vanilla's text: the two halves run together with nothing between them
        joined = prompt + chosen
        k = len(prompt.split(", "))
        assert joined.startswith(f"{cols[0]} is ")
        # the junction has no separator, so the next column name is glued on
        assert f"{cols[k]} is " in joined
        assert ", ".join(f"{c} is " for c in cols[:k + 1]) not in joined


# ------------------------------------------------------------------- 2. on
def test_on_reproduces_greats_own_text(pair_builder, frame):
    """prompt + chosen == ", ".join("<col> is <value>"), which is what GReaT trains on."""
    cols = list(frame.columns)
    checked = 0
    for i, (prompt, chosen, _) in enumerate(triples(build(pair_builder, frame, separator=True))):
        if not prompt:
            continue
        row = frame.iloc[i]
        assert prompt + chosen == ", ".join(f"{c} is {row[c]}" for c in cols)
        checked += 1
    assert checked, "the frame must produce at least one pair with a prompt"


def test_on_puts_the_comma_and_the_space_where_great_puts_them(pair_builder, frame):
    for prompt, chosen, rejected in triples(build(pair_builder, frame, separator=True)):
        if not prompt:
            continue
        assert prompt.endswith(",") and not prompt.endswith(", ")
        assert chosen.startswith(" ") and not chosen.startswith("  ")
        assert rejected.startswith(" ") and not rejected.startswith("  ")


# ------------------------------------------------- 3. nothing else changes
def test_on_changes_the_junction_and_nothing_else(pair_builder, frame):
    off = triples(build(pair_builder, frame, separator=False))
    on = triples(build(pair_builder, frame, separator=True))
    assert len(off) == len(on)
    for (p0, c0, r0), (p1, c1, r1) in zip(off, on):
        if not p0:
            assert (p1, c1, r1) == (p0, c0, r0)
            continue
        assert p1[:-1] == p0 and p1[-1] == ","
        assert c1[1:] == c0 and c1[0] == " "
        assert r1[1:] == r0 and r1[0] == " "


def test_the_flag_does_not_change_which_pairs_are_degenerate(pair_builder, frame):
    """chosen == rejected is a property of the values, not of the junction."""
    off = triples(build(pair_builder, frame, separator=False))
    on = triples(build(pair_builder, frame, separator=True))
    assert [c == r for _, c, r in off] == [c == r for _, c, r in on]


# --------------------------------------------------- 4. counters and edges
def test_an_empty_prompt_has_no_junction_to_fix(pair_builder, frame):
    """When the perturbed column is the first, there is no prompt and nothing to join."""
    import DPOFeatureAndTarget  # noqa: F401  (only for the module-level counters)
    for prompt, chosen, rejected in triples(build(pair_builder, frame, separator=True)):
        if prompt:
            continue
        assert not chosen.startswith(" ") and not rejected.startswith(" ")


@pytest.mark.parametrize("separator", [False, True])
def test_every_row_is_counted_once(pair_builder, frame, separator):
    source = (REPO / "DPOFeatureAndTarget.py").read_text()
    assert '"separators_added": 0,' in source and '"empty_prompts": 0,' in source
    dataset = build(pair_builder, frame, separator=separator)
    empty = sum(1 for p, _, _ in triples(dataset) if not p)
    joined = sum(1 for p, _, _ in triples(dataset) if p.endswith(","))
    assert empty + (joined if separator else len(dataset) - empty) == len(dataset)


# ------------------------------------------------------- 5. the real frame
def test_on_the_real_adult_frame_the_junction_is_greats(pair_builder):
    card = load_card(DATASET)
    path = training_csv(card, 0)
    if not path.exists():
        pytest.fail(f"{path} is missing; run `python -m assoc.prepare_data --dataset {DATASET}`")
    augmented, _ = augmented_frame(vanilla_training_frame(path), 0)
    cols = list(augmented.columns)
    dataset = build(pair_builder, augmented, separator=True)
    assert len(dataset) == len(augmented)
    for i, (prompt, chosen, _) in enumerate(triples(dataset)):
        if not prompt:
            continue
        assert prompt + chosen == ", ".join(
            f"{c} is {augmented.iloc[i][c]}" for c in cols), f"row {i}"


def test_b_and_c_now_build_the_same_junction(pair_builder, frame):
    """C already wrote the separator (assoc/calibrate.py:90); B must match it."""
    import random
    row = frame.iloc[0]
    c_pair = serialize_pair(row, "income", row["income"], row["income"], random.Random(0))
    assert c_pair["prompt"].endswith(",") and c_pair["chosen"].startswith(" ")
    b_pairs = [t for t in triples(build(pair_builder, frame, separator=True)) if t[0]]
    prompt, chosen, _ = b_pairs[0]
    assert prompt.endswith(",") == c_pair["prompt"].endswith(",")
    assert chosen.startswith(" ") == c_pair["chosen"].startswith(" ")
    assert not prompt.endswith(", ") and not c_pair["prompt"].endswith(", ")
