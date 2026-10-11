"""Training-free baselines: the hard filter, raking, rejection and resampling.

Protocol §10.1-§10.3 (D1-D3) and §7.5. Ported from
``reference/ar/assoc_audit.py`` (``hard_filter_mask``, ``rake``,
``rejection_sample``, ``importance_resample``), same logic.
"""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np
import pandas as pd

from .metrics import ess_fraction
from .rules import Rule, region_mask


def hard_filter_mask(
    oh: pd.DataFrame, pairs: Sequence[dict] = (), hard_rules: Sequence[Rule] = ()
) -> np.ndarray:
    """D1: drop rows with a forbidden pair, or breaking a zero-exception hard rule."""
    keep = np.ones(len(oh), dtype=bool)
    for p in pairs:
        a, b = p["pair"]
        if a in oh and b in oh:
            keep &= ~(oh[a].to_numpy() & oh[b].to_numpy())
    for r in hard_rules:                           # only zero-exception rules are enforced
        if r.stats.get("target", 0) < 1.0:
            continue
        a = region_mask(oh, r.lhs)
        keep &= ~(a & ~oh[r.rhs].to_numpy())
    return keep


def rake(
    oh: pd.DataFrame,
    rules: Sequence[Rule],
    targets: Sequence[float],
    iters: int = 200,
    tol: float = 1e-4,
):
    """D2/D3 and method C's lambda: IPF so each region's weighted confidence hits its target.

    Returns ``(weights, lambda per rule, stuck per rule)``. A rule is stuck when
    its region, or one of its two sides, is empty: raking cannot create rows
    that were never generated.
    """
    w = np.ones(len(oh))
    A = []
    for r in rules:
        a = region_mask(oh, r.lhs)
        A.append((a, oh[r.rhs].to_numpy()))
    lam = np.zeros(len(rules))
    stuck = np.zeros(len(rules), dtype=bool)
    for _ in range(iters):
        dev = 0.0
        for k, ((a, b), t) in enumerate(zip(A, targets)):
            sA, s1 = w[a].sum(), w[a & b].sum()
            s0 = sA - s1
            if sA == 0 or s1 == 0 or s0 == 0:
                stuck[k] = True                    # cannot create what was never generated
                continue
            dev = max(dev, abs(s1 / sA - t))
            a1, a0 = t * sA / s1, (1 - t) * sA / s0
            w[a & b] *= a1
            w[a & ~b] *= a0
            lam[k] += math.log(a1 / a0)
        if dev < tol:
            break
    return w, lam, stuck


def rejection_sample(w, n_out: int, rng: np.random.Generator):
    """D2: accept row i with probability ``w_i / max(w)``."""
    w = np.asarray(w, dtype=float)
    acc = rng.random(len(w)) < (w / w.max())
    idx = np.flatnonzero(acc)[:n_out]
    return idx, float(acc.mean())


def importance_resample(w, n_out: int, rng: np.random.Generator):
    """D3: draw ``n_out`` rows with replacement, P(i) proportional to ``w_i``."""
    w = np.asarray(w, dtype=float)
    idx = rng.choice(len(w), size=n_out, replace=True, p=w / w.sum())
    return idx, 1.0 - len(np.unique(idx)) / n_out


def efficiency(
    *,
    keep_mask: np.ndarray | None = None,
    weights: np.ndarray | None = None,
    acceptance: float | None = None,
    duplicate_share: float | None = None,
    rules_stuck: int | None = None,
) -> dict:
    """Protocol §7.5 filter-efficiency metrics, as far as the inputs allow."""
    out: dict[str, float | int | None] = {}
    if keep_mask is not None:
        out["keep_rate"] = float(np.mean(keep_mask))
    if acceptance is not None:
        out["acceptance"] = float(acceptance)
        out["rows_per_kept_row"] = float("inf") if acceptance == 0 else 1.0 / float(acceptance)
    if duplicate_share is not None:
        out["duplicate_share"] = float(duplicate_share)
    if weights is not None:
        out["ess_fraction"] = ess_fraction(weights)
    if rules_stuck is not None:
        out["rules_stuck"] = int(rules_stuck)
    return out
