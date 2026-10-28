"""C-joint, the whole-row pair mode of method C (S71; status.md §2.19-§2.24).

Two kinds of check:

* the builder's contract, on a small hand-made pool: the shared start prompt,
  the serialisation, the chosen row being the heavier one, the soft label being
  sigmoid(beta * |log-weight difference|), determinism, and refusing to run when
  there is nothing to train on;
* that the codebase rebuilds, byte for byte, the exact pairs that were trained
  and scored when C-joint was validated (the diagnostic runs of 2026-10-26/27).
  Those need B's real pools, which live in the git-ignored ``runs/`` tree, so
  they are skipped where the pools are absent.
"""
from __future__ import annotations

import hashlib
import json
import math

import numpy as np
import pandas as pd
import pytest
import yaml

from assoc.calibrate import (
    JOINT_ITEM,
    PAIR_FIELDS,
    CalibrateError,
    build_joint_pairs,
    build_pairs_for_seed,
)
from assoc.cards import load_card
from assoc.config import ConfigError, load_phase2_config, phase2_path
from assoc.paths import REPO


def _pool(n=300, seed=0):
    rng = np.random.default_rng(seed)
    pool = pd.DataFrame({
        "first": rng.choice([20, 30, 40], size=n),
        "colour": rng.choice(["red", "blue"], size=n),
        "size": rng.integers(0, 5, size=n),
        "uid": np.arange(n),                     # makes every row's text unique
    })
    weights = np.exp(rng.normal(0.0, 1.0, size=n))
    return pool, weights


def _weight_of(pool, weights):
    """The weight of a row, looked up from its serialised text."""
    out = {}
    for i, row in pool.iterrows():
        text = f"first is {row['first']}, colour is {row['colour']}, size is {row['size']}, uid is {row['uid']}"
        out[text] = weights[i]
    return out


def test_pairs_share_the_start_prompt_and_serialise_the_rest_in_column_order():
    pool, weights = _pool()
    pairs, stats = build_joint_pairs(pool, weights, n_pairs=200, seed=0)
    assert len(pairs) == 200 and stats["n_pairs"] == 200 and stats["start_column"] == "first"
    for p in pairs:
        assert set(p) == set(PAIR_FIELDS)
        assert p["prompt"] in {"first is 20,", "first is 30,", "first is 40,"}
        for side in ("chosen", "rejected"):
            assert p[side].startswith(" colour is ")
            assert p[side].index("colour is") < p[side].index("size is") < p[side].index("uid is")
        assert p["rule_item"] == JOINT_ITEM


def test_the_chosen_row_is_the_heavier_one_and_q_encodes_the_weight_ratio():
    pool, weights = _pool()
    lookup = _weight_of(pool, weights)
    beta, cap, floor = 1.0, 3.0, 0.05
    pairs, _ = build_joint_pairs(pool, weights, n_pairs=200, lam_cap=cap, beta=beta,
                                 min_abs_log_weight_diff=floor, seed=1)
    for p in pairs:
        w_c = lookup[p["prompt"] + p["chosen"]]
        w_r = lookup[p["prompt"] + p["rejected"]]
        diff = math.log(w_c) - math.log(w_r)
        assert diff >= floor                                  # heavier row chosen, no tiny gaps
        assert p["lam"] == pytest.approx(min(diff, cap))
        assert p["pref_prob"] == pytest.approx(1.0 / (1.0 + math.exp(-beta * p["lam"])))


def test_beta_sets_the_soft_label_so_the_optimum_stays_at_the_weights():
    """At the soft-label DPO optimum beta * margin = logit(q), so q = sigmoid(beta * lam)
    puts the margin at lam, the log-weight difference, for any beta (as in single mode)."""
    pool, weights = _pool()
    pairs, _ = build_joint_pairs(pool, weights, n_pairs=50, beta=0.5, seed=2)
    for p in pairs:
        q = p["pref_prob"]
        assert math.log(q / (1 - q)) / 0.5 == pytest.approx(p["lam"])


def test_the_same_seed_gives_the_same_pairs_and_another_seed_does_not():
    pool, weights = _pool()
    a, _ = build_joint_pairs(pool, weights, n_pairs=100, seed=3)
    b, _ = build_joint_pairs(pool, weights, n_pairs=100, seed=3)
    c, _ = build_joint_pairs(pool, weights, n_pairs=100, seed=4)
    assert a == b and a != c


def test_refuses_when_no_two_rows_share_a_start_value():
    pool, weights = _pool()
    pool["first"] = np.arange(len(pool))                    # every start value unique
    with pytest.raises(CalibrateError, match="share a value of the start column"):
        build_joint_pairs(pool, weights, n_pairs=10, seed=0)


def test_refuses_when_the_weights_are_flat():
    """Flat weights mean B already meets the targets: nothing to calibrate."""
    pool, _ = _pool()
    with pytest.raises(CalibrateError, match="nearly flat"):
        build_joint_pairs(pool, np.ones(len(pool)), n_pairs=10, seed=0)


def test_refuses_weights_that_do_not_match_the_pool():
    pool, weights = _pool()
    with pytest.raises(CalibrateError, match="weights for a pool"):
        build_joint_pairs(pool, weights[:-1], n_pairs=10, seed=0)


# ------------------------------------------------------------- the settings
def test_the_protocol_runs_joint_mode_with_the_validated_settings():
    cfg = load_phase2_config()
    assert cfg["pairs"]["mode"] == "joint"
    assert int(cfg["pairs"]["n_pairs"]) == 12000                  # §2.22
    assert float(cfg["pairs"]["min_abs_log_weight_diff"]) == 0.05
    assert float(cfg["pairs"]["lam_cap"]) == 3.0
    assert float(cfg["pairs"]["beta"]) == float(cfg["loss"]["beta"]) == 1.0


def test_an_unknown_pair_mode_is_refused(tmp_path):
    cfg = yaml.safe_load(phase2_path().read_text())
    cfg["pairs"]["mode"] = "both"
    path = tmp_path / "phase2.yaml"
    path.write_text(yaml.safe_dump(cfg))
    with pytest.raises(ConfigError, match="pairs.mode"):
        load_phase2_config(path)


# ------------------------------------- the pairs that were trained and scored
# sha256 of each validated pairs.jsonl, as written under runs/adult/diagnostic/:
# Cjoint_s{0,1,2} (4,000 pairs, status.md §2.19, §2.21) and Cjoint_tuned_s0
# (12,000 pairs, §2.22). Serialised exactly as `calibrate.run` writes them.
VALIDATED = {
    (0, 4000): "3303ec45a0e6fa64a6c9e4d8dfba71b40dc3c6913beedb1b6fc2aef2eb8ccd8e",
    (1, 4000): "e6f51e92826d187dda826c8f35d055e18b073b809ed8c2c61338e278a2fe8ba5",
    (2, 4000): "b5ba1517454f082d25493c3e5d6c0c1f8d9ce0f957f273bfb0f86f3a0db9a25e",
    (0, 12000): "de1d4e101df0fcfb72d2ca03a3c630b2a1d769de9d492891b11e786aa8794091",
}


@pytest.mark.parametrize("seed,n_pairs", sorted(VALIDATED))
def test_the_codebase_rebuilds_the_validated_pairs(seed, n_pairs, tmp_path):
    pool = REPO / "runs" / "adult" / "phase2" / f"s{seed}" / "pool" / "samples.csv"
    if not pool.exists():
        pytest.skip(f"B's seed-{seed} pool is not on this machine ({pool})")
    cfg = yaml.safe_load(phase2_path().read_text())
    cfg["pairs"]["n_pairs"] = n_pairs
    path = tmp_path / "phase2.yaml"
    path.write_text(yaml.safe_dump(cfg))
    built = build_pairs_for_seed(load_card("adult"), seed, config_path=path)
    assert built["pair_mode"] == "joint"
    assert built["noise_gate"]["n_kept"] == built["noise_gate"]["n_rules"]   # every rule raked
    text = "".join(json.dumps({k: p[k] for k in PAIR_FIELDS}) + "\n" for p in built["pairs"])
    assert hashlib.sha256(text.encode()).hexdigest() == VALIDATED[(seed, n_pairs)]
