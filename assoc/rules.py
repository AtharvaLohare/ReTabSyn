"""Mining, validation, targets, groups and forbidden pairs (protocol §4.2-§4.7).

Ported from ``reference/ar/assoc_audit.py`` (``mine_candidates``,
``validate_rules``, ``finalize_rules``, ``prune_redundant``,
``split_target_heldout``, ``forbidden_pairs``, ``wilson``, ``_counts``), with
the same logic. Every setting is an argument; the values come from
``configs/ar/rules.yaml``, which carries protocol S11-S29.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from statsmodels.stats.multitest import multipletests

from .itemize import Itemizer, item_column


@dataclass
class Rule:
    """An association rule ``A -> b``: ``lhs`` is a tuple of items, ``rhs`` one item."""

    lhs: tuple
    rhs: str
    stats: dict = field(default_factory=dict)

    def name(self) -> str:
        return "{" + ", ".join(self.lhs) + "} -> {" + self.rhs + "}"

    def to_json(self) -> dict:
        return {
            "name": self.name(),
            "lhs": list(self.lhs),
            "rhs": self.rhs,
            "rhs_column": item_column(self.rhs),
            "stats": {k: _plain(v) for k, v in self.stats.items()},
        }

    @classmethod
    def from_json(cls, payload: dict) -> "Rule":
        return cls(tuple(payload["lhs"]), payload["rhs"], dict(payload.get("stats") or {}))


def _plain(value):
    if isinstance(value, (np.floating, float)):
        return None if (isinstance(value, float) and math.isnan(value)) or (
            isinstance(value, np.floating) and np.isnan(value)
        ) else float(value)
    if isinstance(value, (np.integer, int)):
        return int(value)
    return value


def region_mask(oh: pd.DataFrame, lhs: Iterable[str]) -> np.ndarray:
    """Rows inside the rule's region A (every LHS item present)."""
    a = np.ones(len(oh), dtype=bool)
    for item in lhs:
        a &= oh[item].to_numpy() if item in oh else np.zeros(len(oh), bool)
    return a


def counts(oh: pd.DataFrame, lhs, rhs) -> tuple[int, int, int, int]:
    """``(n_A, n_Ab, n_b, n)`` for one rule on one item matrix."""
    a = region_mask(oh, lhs)
    b = oh[rhs].to_numpy() if rhs in oh else np.zeros(len(oh), bool)
    return int(a.sum()), int((a & b).sum()), int(b.sum()), len(oh)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson 95% interval for a proportion (S24)."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def _fisher_greater(nA: int, nAB: int, nB: int, n: int) -> float:
    return fisher_exact(
        [[nAB, nA - nAB], [nB - nAB, n - nA - nB + nAB]], alternative="greater"
    )[1]


# ------------------------------------------------------------------- mining
def mine_candidates(
    oh_mine: pd.DataFrame,
    target_column: str,
    min_support: float = 0.02,
    max_lhs: int = 2,
    min_conf: float = 0.5,
    min_lift: float = 1.2,
    min_improvement: float = 0.02,
    explore_alpha: float = 0.05,
) -> list[Rule]:
    """Protocol §4.2 on the mining half. ``target_column`` may not be a consequent (S21)."""
    from mlxtend.frequent_patterns import fpgrowth

    fi = fpgrowth(oh_mine, min_support=min_support, use_colnames=True, max_len=max_lhs + 1)
    supp = {frozenset(s): float(v) for s, v in zip(fi["itemsets"], fi["support"])}
    n = len(oh_mine)
    out: list[Rule] = []
    for s, v in supp.items():
        if len(s) < 2:
            continue
        for c in s:
            if item_column(c) == target_column:
                continue                                  # consequent is never the target (S21)
            lhs = s - {c}
            conf = v / supp[lhs]
            lift = conf / supp[frozenset([c])]
            if conf < min_conf or lift < min_lift:
                continue
            productive = all(
                conf > supp[(lhs - {a}) | {c}] / supp[lhs - {a}] + min_improvement for a in lhs
            ) if len(lhs) >= 2 else True
            if not productive:
                continue
            nA, nAB, nB = round(supp[lhs] * n), round(v * n), round(supp[frozenset([c])] * n)
            p = _fisher_greater(nA, nAB, nB, n)
            if p > explore_alpha:
                continue
            out.append(
                Rule(
                    tuple(sorted(lhs)),
                    c,
                    dict(conf_mine=conf, lift_mine=lift, supp_mine=v, p_mine=p),
                )
            )
    return out


def validate_rules(
    candidates: Sequence[Rule], oh_val: pd.DataFrame, alpha: float = 0.05, method: str = "holm"
) -> list[Rule]:
    """Protocol §4.3: one-sided Fisher on the validation half, Holm over all candidates."""
    if not candidates:
        return []
    pvals = []
    for r in candidates:
        nA, nAB, nB, n = counts(oh_val, r.lhs, r.rhs)
        p = _fisher_greater(nA, nAB, nB, n)
        r.stats.update(nA_val=nA, conf_val=(nAB / nA if nA else np.nan), p_val=p)
        pvals.append(p)
    keep = multipletests(pvals, alpha=alpha, method=method)[0]
    return [r for r, k in zip(candidates, keep) if k]


def finalize_rules(
    rules: Sequence[Rule], oh_train: pd.DataFrame, hard_threshold: float = 0.98
) -> list[Rule]:
    """Protocol §4.4 step 1: pooled target on all training rows, Wilson interval, hard/soft."""
    for r in rules:
        nA, nAB, nB, n = counts(oh_train, r.lhs, r.rhs)
        t = nAB / nA
        lo, hi = wilson(nAB, nA)
        r.stats.update(
            nA_train=nA,
            nAb_train=nAB,
            nb_train=nB,
            target=t,
            target_lo=lo,
            target_hi=hi,
            kind=("hard" if t >= hard_threshold else "soft"),
        )
    return list(rules)


def prune_redundant(
    rules: Sequence[Rule], oh_train: pd.DataFrame, max_jaccard: float = 0.8
) -> list[Rule]:
    """Protocol §4.4 step 2: drop a rule whose region overlaps a kept rule with the same RHS."""
    regions: dict[str, list] = {}
    kept: list[Rule] = []
    for r in sorted(rules, key=lambda r: (len(r.lhs), -r.stats.get("nA_train", 0))):
        a = region_mask(oh_train, r.lhs)
        ok = True
        for _, a2 in regions.get(r.rhs, []):
            inter, union = (a & a2).sum(), (a | a2).sum()
            if union and inter / union > max_jaccard:
                ok = False
                break
        if ok:
            kept.append(r)
            regions.setdefault(r.rhs, []).append((r, a))
    return kept


def split_target_heldout(
    rules: Sequence[Rule], seed: int = 0, frac_target: float = 0.6
) -> tuple[list[Rule], list[Rule]]:
    """Protocol §4.4 step 3: split by consequent column, shuffled with the seed."""
    cols = sorted({item_column(r.rhs) for r in rules})
    rng = np.random.default_rng(seed)
    rng.shuffle(cols)
    k = max(1, int(round(frac_target * len(cols))))
    tcols = set(cols[:k]) if len(cols) > 1 else set(cols)
    target = [r for r in rules if item_column(r.rhs) in tcols]
    heldout = [r for r in rules if item_column(r.rhs) not in tcols]
    return target, heldout


def forbidden_pairs(
    oh_mine: pd.DataFrame, oh_val: pd.DataFrame, min_expected: float = 5.0, alpha: float = 0.05
) -> list[dict]:
    """Protocol §4.5: pairs never seen together in either half, Poisson zero-count test + Holm."""
    items = list(oh_mine.columns)
    cols = np.array([item_column(i) for i in items])
    Xm = oh_mine.to_numpy().astype(np.int32)
    Xv = oh_val.reindex(columns=items, fill_value=False).to_numpy().astype(np.int32)
    Cm, Cv = Xm.T @ Xm, Xv.T @ Xv
    pm, pv = Xm.mean(0), Xv.mean(0)
    Em, Ev = len(Xm) * np.outer(pm, pm), len(Xv) * np.outer(pv, pv)
    cand = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if cols[i] == cols[j] or Cm[i, j] > 0 or Em[i, j] < min_expected:
                continue
            if Cv[i, j] > 0:
                continue
            cand.append((items[i], items[j], float(Em[i, j]), float(Ev[i, j]), math.exp(-Ev[i, j])))
    if not cand:
        return []
    keep = multipletests([c[4] for c in cand], alpha=alpha, method="holm")[0]
    return [
        dict(pair=[c[0], c[1]], E_mine=c[2], E_val=c[3], p=c[4])
        for c, k in zip(cand, keep)
        if k
    ]


# ----------------------------------------------------------------- pipeline
def build_rule_sets(
    train: pd.DataFrame,
    mine: pd.DataFrame,
    val: pd.DataFrame,
    numeric_cols: Iterable[str],
    target_column: str,
    exclude: Iterable[str] = (),
    settings: dict | None = None,
    seed: int = 0,
) -> dict:
    """The whole CPU rule pipeline for one seed (protocol §4.1-§4.5).

    ``settings`` is the resolved ``configs/ar/rules.yaml`` mapping.
    """
    cfg = settings or {}
    itemizer_cfg = dict(cfg.get("itemizer") or {})
    mining_cfg = dict(cfg.get("mining") or {})
    validation_cfg = dict(cfg.get("validation") or {})
    groups_cfg = dict(cfg.get("groups") or {})
    forbidden_cfg = dict(cfg.get("forbidden") or {})

    itz = Itemizer(numeric_cols, exclude=exclude, **itemizer_cfg).fit(train)
    vocab = itz.vocab(train)
    oh_tr, oh_mi, oh_va = (itz.onehot(d, vocab) for d in (train, mine, val))

    cands = mine_candidates(oh_mi, target_column, **mining_cfg)
    validated = finalize_rules(
        validate_rules(cands, oh_va, **validation_cfg),
        oh_tr,
        hard_threshold=groups_cfg.get("hard_threshold", 0.98),
    )
    forb = forbidden_pairs(oh_mi, oh_va, **forbidden_cfg)

    soft_all = [r for r in validated if r.stats["kind"] == "soft"]
    soft = prune_redundant(soft_all, oh_tr, max_jaccard=groups_cfg.get("max_jaccard", 0.8))
    hard = [r for r in validated if r.stats["kind"] == "hard"]
    target, heldout = split_target_heldout(
        soft, seed=seed, frac_target=groups_cfg.get("frac_target", 0.6)
    )
    for group, rules in (("target", target), ("held-out", heldout), ("hard", hard)):
        for r in rules:
            r.stats["group"] = group

    return dict(
        itemizer=itz,
        vocab=vocab,
        n_candidates=len(cands),
        validated=validated,
        soft_all=soft_all,
        soft=soft,
        hard=hard,
        target=target,
        heldout=heldout,
        forbidden=forb,
    )


def leverage(rule: Rule, n_rows: int) -> float:
    """supp(A u b) - supp(A) supp(b) on the training rows (the S24 counts)."""
    st, n = rule.stats, float(n_rows)
    return st["nAb_train"] / n - (st["nA_train"] / n) * (st["nb_train"] / n)


def top_k_rules(rules: Sequence[Rule], k: int, *, n_rows: int,
                rank: str = "leverage") -> tuple[list[Rule], dict]:
    """The ``k`` rules ranked highest by ``rank``, in their original order.

    C's rule subset (``pairs.top_k``, user 2026-11-02). Ties keep the earlier
    rule. Returns the kept rules and a record of the selection for the manifest.
    """
    if rank != "leverage":
        raise ValueError(f"unknown top-k rank {rank!r}; expected 'leverage'")
    if int(k) < 1:
        raise ValueError("top_k must be at least 1")
    scores = [leverage(r, n_rows) for r in rules]
    order = sorted(range(len(rules)), key=lambda i: -scores[i])
    keep = sorted(order[: int(k)])
    return [rules[i] for i in keep], {
        "top_k": int(k),
        "rank": rank,
        "n_rules": len(rules),
        "n_kept": len(keep),
        "kept": [{"rule": rules[i].name(), "score": float(scores[i])} for i in keep],
    }


def gate1(rule_sets: dict, min_rules: int = 20, target_range=(0.6, 0.97)) -> dict:
    """Gate 1 (S29, §4.7): validated soft rules, before duplicate removal, in the window."""
    lo, hi = float(target_range[0]), float(target_range[1])
    n = sum(1 for r in rule_sets["soft_all"] if lo <= r.stats["target"] <= hi)
    return {
        "count": int(n),
        "min_rules": int(min_rules),
        "target_range": [lo, hi],
        "passes": bool(n >= min_rules),
    }
