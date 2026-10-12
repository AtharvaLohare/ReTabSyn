"""The protocol §5.2 degenerate-perturbation guard, proved four ways.

The guard (Q14, option (a), the user on 2026-10-13) lets
``DPOFeatureAndTarget.create_perturbed_dataset`` leave a column unperturbed when
that column offers no other value -- a constant column, or quantile edges that
collapse to one bin -- instead of raising. It is OFF by default, so without the
flag the file behaves exactly as before and still raises.

What is proved here, in the order the decision asked for:

1. **Full-run identity on a non-degenerate frame.** With no degenerate column
   the guard can never fire, and both settings must produce byte-identical
   pairs. Both runs are fully deterministic, because the function seeds
   ``random`` and ``numpy`` itself (``DPOFeatureAndTarget.py:35-36`` on ``main``).
2. **Prefix identity on the real Adult frame.** Unguarded, the function raises
   at a known row; the partial list it had built is recovered from its own
   frame in the traceback and must equal the guarded run's first pairs.
3. **It fires exactly where vanilla cannot run:** 816 / 379 / 805 times for
   Adult seeds 0 / 1 / 2, only on ``capital-gain`` / ``capital-loss``, only in
   the numeric branch, with the identical-pair counts split by cause. See the
   note on ``EXPECTED_FIRINGS`` for why these are not the 450 / 200 / 432 the
   first diagnostic counted.
4. The static half -- that the diff against ``main`` is the §5.2 list and this
   guard and nothing else -- is ``tests/test_vanilla_flags.py``.

The function is loaded from the file's own source, so ``main()`` at the bottom
of that file never runs. These tests need the prepared Adult data and fail,
rather than skip, when it is missing (§13 G11). Each Adult seed is built twice
and cached, because one 6,000-row build takes about a minute.
"""
from __future__ import annotations

import contextlib
import io

import pytest

from assoc.augment import augmented_frame, vanilla_training_frame
from assoc.cards import load_card
from assoc.paths import REPO
from assoc.vanilla import training_csv

DATASET = "adult"                 # the reference dataset (S01)
# How often the guard fires, measured with the guard itself on 2026-10-13, at
# the arguments the protocol §5.3 command really uses: p = 1, because
# --split_ratio defaults to 1 and vanilla reads it as "probability of a second
# perturbed pair" (audit quirk #5), so every row perturbs two pairs. The seed-0
# numbers below are the ones the real B run printed in its own log (job 41429,
# status.md §2.10), so this test and the GPU run agree.
#
# Two earlier counts are not these, on purpose. The diagnostic that found the
# bug counted 450 / 200 / 432 and a first guarded measurement 429 / 206 / 451:
# both used the function's own default p = 0.1 (one pair per row), and the
# diagnostic additionally let vanilla take the np.random.uniform draw after the
# failing line, which the guard does not. Either difference shifts the shared
# random stream from the first firing on. What does not shift, and is asserted
# below: the guard fires only in the numeric branch and only on the two
# point-mass columns.
EXPECTED_FIRINGS = {0: 816, 1: 379, 2: 805}
EXPECTED_SKIP_COLUMNS = {
    0: {"capital-gain": 420, "capital-loss": 396},
    1: {"capital-loss": 379},
    2: {"capital-gain": 414, "capital-loss": 391},
}
FIRST_CRASH_ROW = {0: 12, 1: 10, 2: 0}
DEGENERATE_COLUMNS = {"capital-gain", "capital-loss"}
# The slice to exec: everything above ``def main(``, i.e. the imports and
# create_perturbed_dataset, so the file's bottom-level ``main(args)`` never runs.

_CACHE: dict = {}


@pytest.fixture(scope="module")
def pair_builder():
    """``create_perturbed_dataset`` from the file, without running ``main()``."""
    source = (REPO / "DPOFeatureAndTarget.py").read_text().split("\n")
    cut = next(i for i, line in enumerate(source) if line.startswith("def main("))
    namespace: dict = {"__name__": "vanilla_pair_builder"}
    with contextlib.redirect_stdout(io.StringIO()):
        exec("\n".join(source[:cut]), namespace)
    assert "create_perturbed_dataset" in namespace, "the source slice must define the builder"
    assert "PERTURBATION_STATS" in namespace, "the guard's counters must be module-level"
    return namespace["create_perturbed_dataset"]


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


def _frame(card, seed: int):
    path = training_csv(card, seed)
    if not path.exists():
        pytest.fail(
            f"{path} is missing; run `python -m assoc.prepare_data --dataset {card.name}` "
            f"(§13 G11: this test fails rather than skips)"
        )
    train = vanilla_training_frame(path)
    augmented, _ = augmented_frame(train, seed)
    return augmented


def _build(builder, frame, *, allow: bool):
    """One run of the real function, with its prints swallowed."""
    with contextlib.redirect_stdout(io.StringIO()):
        # p = 1 and shuffle = True are what the §5.3 command passes
        # (--split_ratio defaults to 1, --shuffle 1).
        return builder(frame, frame.columns[-1], 1, True,
                       perturb_target_prob=0.5, allow_degenerate=allow)


def _pairs(dataset) -> list[tuple]:
    return [(row["prompt"], row["chosen"], row["rejected"]) for row in dataset]


def _both_runs(builder, card, seed: int) -> dict:
    """``(unguarded prefix, guarded pairs, counters)`` for one Adult seed, cached."""
    if seed in _CACHE:
        return _CACHE[seed]
    frame = _frame(card, seed)

    prefix = None
    error = None
    try:
        _build(builder, frame, allow=False)
    except ValueError as exc:                       # vanilla's own failure
        error = exc
        trace = exc.__traceback__
        while trace is not None:
            if trace.tb_frame.f_code.co_name == "create_perturbed_dataset":
                prefix = [
                    (row["prompt"], row["chosen"], row["rejected"])
                    for row in trace.tb_frame.f_locals["data"]
                ]
            trace = trace.tb_next

    guarded = _pairs(_build(builder, frame, allow=True))
    stats = dict(builder.__globals__["PERTURBATION_STATS"])
    stats["skip_columns"] = dict(stats["skip_columns"])
    _CACHE[seed] = {"rows": len(frame), "error": error, "prefix": prefix,
                    "guarded": guarded, "stats": stats}
    return _CACHE[seed]


# ------------------------------------------------- 1. full-run identity
def test_the_guard_changes_nothing_when_it_cannot_fire(pair_builder, card):
    """A frame with no degenerate column must give byte-identical pairs."""
    frame = _frame(card, 0).drop(columns=sorted(DEGENERATE_COLUMNS)).head(1000)
    off = _pairs(_build(pair_builder, frame, allow=False))
    on = _pairs(_build(pair_builder, frame, allow=True))
    assert len(off) == len(frame) == 1000
    assert off == on, "the guard changed a pair on a frame where it cannot fire"
    assert pair_builder.__globals__["PERTURBATION_STATS"]["degenerate_skips"] == 0


# ------------------------------------------- 2. prefix identity on Adult
@pytest.mark.parametrize("seed", sorted(EXPECTED_FIRINGS))
def test_identical_until_the_row_where_vanilla_raises(pair_builder, card, seed):
    run = _both_runs(pair_builder, card, seed)
    assert run["error"] is not None, "unguarded vanilla must still raise"
    assert "cannot be empty" in str(run["error"])
    assert run["prefix"] is not None, "could not recover the unguarded run's pairs"
    assert len(run["prefix"]) == FIRST_CRASH_ROW[seed], (
        f"vanilla raised after {len(run['prefix'])} rows, expected "
        f"{FIRST_CRASH_ROW[seed]} (status.md §2.10)"
    )
    assert len(run["guarded"]) == run["rows"]
    assert run["guarded"][:len(run["prefix"])] == run["prefix"], (
        "the guarded run differs from vanilla before the first firing"
    )


# ------------------------------------ 3. it fires only where vanilla cannot run
@pytest.mark.parametrize("seed", sorted(EXPECTED_FIRINGS))
def test_the_guard_fires_exactly_as_measured(pair_builder, card, seed):
    stats = _both_runs(pair_builder, card, seed)["stats"]
    assert stats["allow_degenerate"] is True
    assert stats["rows"] == _both_runs(pair_builder, card, seed)["rows"]
    assert stats["degenerate_skips"] == EXPECTED_FIRINGS[seed]
    assert stats["skips_numeric"] == EXPECTED_FIRINGS[seed]
    assert stats["skips_categorical"] == 0, "Adult has no constant column"
    assert set(stats["skip_columns"]) <= DEGENERATE_COLUMNS, stats["skip_columns"]
    assert stats["skip_columns"] == EXPECTED_SKIP_COLUMNS[seed]
    assert sum(stats["skip_columns"].values()) == EXPECTED_FIRINGS[seed]


@pytest.mark.parametrize("seed", sorted(EXPECTED_FIRINGS))
def test_identical_pairs_are_counted_by_cause(pair_builder, card, seed):
    """chosen == rejected has two causes, and they are counted apart (§4.3)."""
    stats = _both_runs(pair_builder, card, seed)["stats"]
    assert (stats["identical_pairs"]
            == stats["identical_pairs_after_skip"] + stats["identical_pairs_without_skip"])
    assert stats["identical_pairs_without_skip"] > 0, "audit quirk #2 produces some of these"
    assert stats["rows_with_skip"] > 0
    assert stats["identical_pairs_after_skip"] <= stats["rows_with_skip"]


def test_a_constant_column_is_the_other_degenerate_case(pair_builder, card):
    """The categorical branch: a constant column offers no other value."""
    frame = _frame(card, 0).drop(columns=sorted(DEGENERATE_COLUMNS)).head(600).copy()
    constant = frame.columns[1]
    frame[constant] = frame[constant].iloc[0]
    with pytest.raises(ValueError, match="cannot be empty"):
        _build(pair_builder, frame, allow=False)
    _build(pair_builder, frame, allow=True)
    stats = pair_builder.__globals__["PERTURBATION_STATS"]
    assert stats["skips_categorical"] > 0
    assert stats["skips_numeric"] == 0
    assert set(stats["skip_columns"]) == {constant}
