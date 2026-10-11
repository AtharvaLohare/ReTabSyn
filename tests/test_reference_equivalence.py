"""The port must agree with ``reference/ar/assoc_audit.py`` function by function.

``reference/ar/`` is read-only provenance: ``assoc/`` never imports it, but a
test may, to check equivalence (CLAUDE.md). These tests use the prepared
reference-dataset rows and FAIL, rather than skip, when they are missing
(§13 G11). The test split is never read here.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from assoc.cards import load_card
from assoc.config import load_rules_config
from assoc.data import read_table
from assoc.itemize import Itemizer
from assoc.metrics import calibration_metrics, confidences, forbidden_violation_rate
from assoc.paths import REPO, runs_root
from assoc.prepare_data import data_dir
from assoc import rules as rules_mod

DATASET = "adult"          # the reference dataset (S01); not a column or a value
SEED = 0


@pytest.fixture(scope="module")
def reference():
    """Import the reference script by path, without putting it on sys.path."""
    path = REPO / "reference" / "ar" / "assoc_audit.py"
    assert path.exists(), f"missing reference script {path}"
    name = "ar_reference_assoc_audit"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module          # dataclasses resolves annotations through sys.modules
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


@pytest.fixture(scope="module")
def frames(card):
    """The prepared seed-0 training rows and their mining and validation halves."""
    data = data_dir(card, smoke=False)
    train_path = data / f"s{SEED}" / f"{card.name}_n{card.n_train}_s{SEED}.csv"
    assert train_path.exists(), (
        f"missing prepared data {train_path}; run `python -m assoc.prepare_data "
        f"--dataset {DATASET}` (roadmap B1)"
    )
    train = read_table(train_path, card)
    mine_idx = json.loads((data / f"s{SEED}" / "mine_idx.json").read_text())
    val_idx = json.loads((data / f"s{SEED}" / "val_idx.json").read_text())
    return (
        train,
        train.iloc[mine_idx].reset_index(drop=True),
        train.iloc[val_idx].reset_index(drop=True),
    )


@pytest.fixture(scope="module")
def both_itemizers(reference, card, frames):
    train, _, _ = frames
    cfg = load_rules_config()["itemizer"]
    ported = Itemizer(card.numeric, exclude=card.transaction_exclude, **cfg).fit(train)
    ref = reference.Itemizer(card.numeric, n_bins=cfg["n_bins"],
                             exclude=card.transaction_exclude).fit(train)
    return ported, ref


def test_itemizer_spec_matches(both_itemizers):
    ported, ref = both_itemizers
    assert ported.cols == ref.cols
    assert sorted(ported.spec) == sorted(ref.spec)
    for col in ported.spec:
        a, b = ported.spec[col], ref.spec[col]
        assert (a["mode"] is None) == (b["mode"] is None)
        if a["mode"] is not None:
            assert float(a["mode"]) == float(b["mode"])
        assert np.array_equal(a["inner"], b["inner"])
        assert a["labels"] == b["labels"]


def test_item_frame_and_onehot_match(both_itemizers, frames):
    ported, ref = both_itemizers
    train, mine, val = frames
    for df in (train, mine, val):
        pd.testing.assert_frame_equal(
            ported.item_frame(df).reset_index(drop=True),
            ref.item_frame(df).reset_index(drop=True),
        )
    vocab_p, vocab_r = ported.vocab(train), list(ref.onehot(train).columns)
    assert vocab_p == vocab_r
    for df in (train, mine, val):
        pd.testing.assert_frame_equal(
            ported.onehot(df, vocab_p).reset_index(drop=True),
            ref.onehot(df, vocab_r).reset_index(drop=True),
        )


@pytest.fixture(scope="module")
def matrices(both_itemizers, frames):
    ported, _ = both_itemizers
    train, mine, val = frames
    vocab = ported.vocab(train)
    return (ported.onehot(train, vocab), ported.onehot(mine, vocab), ported.onehot(val, vocab))


def test_mine_candidates_match(reference, card, matrices):
    _, oh_mine, _ = matrices
    cfg = load_rules_config()["mining"]
    ported = rules_mod.mine_candidates(oh_mine, card.target, **cfg)
    ref = reference.mine_candidates(
        oh_mine, card.target, min_support=cfg["min_support"], max_lhs=cfg["max_lhs"],
        min_conf=cfg["min_conf"], min_lift=cfg["min_lift"],
        min_improvement=cfg["min_improvement"], explore_alpha=cfg["explore_alpha"],
    )
    assert [(r.lhs, r.rhs) for r in ported] == [(r.lhs, r.rhs) for r in ref]
    for a, b in zip(ported, ref):
        for key in b.stats:
            assert a.stats[key] == pytest.approx(b.stats[key])


def test_validate_finalize_prune_and_split_match(reference, card, matrices):
    oh_tr, oh_mine, oh_val = matrices
    cfg = load_rules_config()
    mcfg, vcfg, gcfg = cfg["mining"], cfg["validation"], cfg["groups"]

    def pipeline(module, kwargs_only=False):
        cands = module.mine_candidates(oh_mine, card.target, **mcfg)
        validated = module.validate_rules(cands, oh_val, alpha=vcfg["alpha"], method=vcfg["method"])
        validated = module.finalize_rules(validated, oh_tr, hard_threshold=gcfg["hard_threshold"])
        soft_all = [r for r in validated if r.stats["kind"] == "soft"]
        soft = module.prune_redundant(soft_all, oh_tr, max_jaccard=gcfg["max_jaccard"])
        target, heldout = module.split_target_heldout(
            soft, seed=SEED, frac_target=gcfg["frac_target"]
        )
        return validated, soft_all, soft, target, heldout

    ported = pipeline(rules_mod)
    ref = pipeline(reference)
    for group_p, group_r in zip(ported, ref):
        assert [(r.lhs, r.rhs) for r in group_p] == [(r.lhs, r.rhs) for r in group_r]
        for a, b in zip(group_p, group_r):
            for key in b.stats:
                value = b.stats[key]
                if isinstance(value, str):
                    assert a.stats[key] == value
                else:
                    assert a.stats[key] == pytest.approx(value, nan_ok=True)


def test_forbidden_pairs_match(reference, matrices):
    _, oh_mine, oh_val = matrices
    cfg = load_rules_config()["forbidden"]
    ported = rules_mod.forbidden_pairs(oh_mine, oh_val, **cfg)
    ref = reference.forbidden_pairs(
        oh_mine, oh_val, min_expected=cfg["min_expected"], alpha=cfg["alpha"]
    )
    assert [tuple(p["pair"]) for p in ported] == [tuple(p["pair"]) for p in ref]
    for a, b in zip(ported, ref):
        assert (a["E_mine"], a["E_val"], a["p"]) == pytest.approx((b["E_mine"], b["E_val"], b["p"]))


def test_confidences_and_metrics_match(reference, card, matrices):
    """Metric equivalence, measured between the two training halves (no test rows)."""
    oh_tr, oh_mine, oh_val = matrices
    cfg = load_rules_config()
    cands = rules_mod.mine_candidates(oh_mine, card.target, **cfg["mining"])
    validated = rules_mod.finalize_rules(
        rules_mod.validate_rules(cands, oh_val, **cfg["validation"]), oh_tr
    )
    rules = validated[:40]

    conf_p, conf_r = confidences(oh_mine, rules), reference.confidences(oh_mine, rules)
    pd.testing.assert_frame_equal(conf_p, conf_r)

    m_p = calibration_metrics(confidences(oh_val, rules), confidences(oh_mine, rules),
                              **cfg["metrics"])
    m_r = reference.calibration_metrics(
        reference.confidences(oh_val, rules), reference.confidences(oh_mine, rules),
        soft_max=cfg["metrics"]["soft_max"], high_min=cfg["metrics"]["high_min"],
    )
    for key, value in m_r.items():
        assert m_p[key] == pytest.approx(value, nan_ok=True), key

    forb = rules_mod.forbidden_pairs(oh_mine, oh_val, **cfg["forbidden"])
    assert forbidden_violation_rate(oh_val, forb) == pytest.approx(
        reference.forbidden_violation_rate(oh_val, forb), nan_ok=True
    )


def test_baselines_match(reference, card, matrices):
    from assoc.baselines import hard_filter_mask, importance_resample, rake, rejection_sample

    oh_tr, oh_mine, oh_val = matrices
    cfg = load_rules_config()
    cands = rules_mod.mine_candidates(oh_mine, card.target, **cfg["mining"])
    validated = rules_mod.finalize_rules(
        rules_mod.validate_rules(cands, oh_val, **cfg["validation"]), oh_tr
    )
    soft = [r for r in validated if r.stats["kind"] == "soft"][:20]
    hard = [r for r in validated if r.stats["kind"] == "hard"]
    forb = rules_mod.forbidden_pairs(oh_mine, oh_val, **cfg["forbidden"])
    targets = [r.stats["target"] for r in soft]

    assert np.array_equal(
        hard_filter_mask(oh_tr, forb, hard), reference.hard_filter_mask(oh_tr, forb, hard)
    )
    w_p, lam_p, stuck_p = rake(oh_tr, soft, targets, **cfg["rake"])
    w_r, lam_r, stuck_r = reference.rake(
        oh_tr, soft, targets, iters=cfg["rake"]["iters"], tol=cfg["rake"]["tol"]
    )
    assert np.allclose(w_p, w_r) and np.allclose(lam_p, lam_r)
    assert np.array_equal(stuck_p, stuck_r)

    idx_p, acc_p = rejection_sample(w_p, 500, np.random.default_rng(7))
    idx_r, acc_r = reference.rejection_sample(w_r, 500, np.random.default_rng(7))
    assert np.array_equal(idx_p, idx_r) and acc_p == pytest.approx(acc_r)
    idx2_p, dup_p = importance_resample(w_p, 500, np.random.default_rng(7))
    idx2_r, dup_r = reference.importance_resample(w_r, 500, np.random.default_rng(7))
    assert np.array_equal(idx2_p, idx2_r) and dup_p == pytest.approx(dup_r)


def test_residual_soft_labels_match(reference):
    from assoc.metrics import residual_soft_labels

    model = np.array([0.2, 0.5, 0.88, 0.99])
    target = np.array([0.5, 0.5, 0.80, 0.70])
    lam_p, q_p, or_p = residual_soft_labels(model, target, beta=1.0, temperature=1.0)
    lam_r, q_r, or_r = reference.residual_soft_labels(model, target, beta=1.0, temperature=1.0)
    assert np.allclose(lam_p, lam_r) and np.allclose(q_p, q_r)
    assert list(or_p) == list(or_r)
