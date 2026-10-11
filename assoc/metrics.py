"""Association metrics (protocol §7.1, §7.2; S50, S51).

Ported from ``reference/ar/assoc_audit.py`` (``confidences``,
``calibration_metrics``, ``forbidden_violation_rate``, ``_logit``,
``residual_soft_labels``), with the same logic. ``MAE`` and ``ess`` are added
because §7.1 and §7.5 define them.

Only ``assoc/score.py`` may feed the test split into these functions
(CLAUDE.md); nothing here reads a file.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd

from .rules import Rule, counts

LOGIT_EPS = 1e-3


def logit(p, eps: float = LOGIT_EPS):
    p = np.clip(p, eps, 1 - eps)
    return np.log(p) - np.log1p(-p)


def confidences(oh: pd.DataFrame, rules: Sequence[Rule]) -> pd.DataFrame:
    """Per rule: region size, confidence, region share and consequent base rate."""
    rows = []
    for r in rules:
        nA, nAB, nB, n = counts(oh, r.lhs, r.rhs)
        rows.append(
            dict(
                rule=r.name(),
                nA=nA,
                conf=(nAB / nA if nA else np.nan),
                suppA=nA / n if n else np.nan,
                base=nB / n if n else np.nan,
            )
        )
    return pd.DataFrame(rows, columns=["rule", "nA", "conf", "suppA", "base"])


def calibration_metrics(
    real: pd.DataFrame,
    syn: pd.DataFrame,
    soft_max: float = 0.97,
    high_min: float = 0.70,
    hardening_threshold: float = 0.99,
) -> dict:
    """Protocol §7.1 on two ``confidences()`` frames: the test split and one table.

    A rule whose region is empty in either table is dropped and counted.
    """
    ok = real["nA"].gt(0) & syn["nA"].gt(0)
    ct, cs = real.loc[ok, "conf"].to_numpy(), syn.loc[ok, "conf"].to_numpy()
    w, base = real.loc[ok, "suppA"].to_numpy(), real.loc[ok, "base"].to_numpy()
    err = cs - ct
    direction = np.sign(ct - base)                      # +1 for positive associations
    soft = (ct <= soft_max) & (ct >= high_min)          # rules where exceptions are meaningful
    if not ok.any():
        return dict(
            n_rules=0, MAE=np.nan, wMAE=np.nan, exaggeration=np.nan,
            exception_retention=np.nan, hardening_rate=np.nan, logit_slope=np.nan,
            rules_missing_in_syn=int((~syn["nA"].gt(0)).sum()),
            rules_missing_in_real=int((~real["nA"].gt(0)).sum()),
        )
    X = np.c_[np.ones(int(ok.sum())), logit(ct)]
    W = np.diag(w)
    beta = np.linalg.lstsq(np.sqrt(W) @ X, np.sqrt(W) @ logit(cs), rcond=None)[0]
    return dict(
        n_rules=int(ok.sum()),
        MAE=float(np.mean(np.abs(err))),
        wMAE=float(np.sum(w * np.abs(err)) / np.sum(w)),
        exaggeration=float(np.sum(w * err * direction) / np.sum(w)),   # >0: too strong
        exception_retention=float(
            np.median((1 - cs[soft]) / np.maximum(1 - ct[soft], 1e-9))
        ) if soft.any() else np.nan,
        hardening_rate=float(np.mean(cs[soft] >= hardening_threshold)) if soft.any() else np.nan,
        logit_slope=float(beta[1]),
        rules_missing_in_syn=int((~syn["nA"].gt(0)).sum()),
        rules_missing_in_real=int((~real["nA"].gt(0)).sum()),
    )


def forbidden_violation_rate(oh: pd.DataFrame, pairs: Sequence[dict]) -> float:
    """Protocol §7.2: share of rows containing at least one forbidden pair."""
    if not pairs:
        return np.nan
    bad = np.zeros(len(oh), dtype=bool)
    for p in pairs:
        a, b = p["pair"]
        if a in oh and b in oh:
            bad |= oh[a].to_numpy() & oh[b].to_numpy()
    return float(bad.mean())


def ess(weights) -> float:
    """Effective sample size (protocol §7.5): ``(sum w)^2 / sum w^2``."""
    w = np.asarray(weights, dtype=float)
    denom = float(np.sum(w ** 2))
    if denom == 0:
        return float("nan")
    return float(np.sum(w) ** 2 / denom)


def ess_fraction(weights) -> float:
    """ESS divided by the number of rows (protocol §7.5)."""
    w = np.asarray(weights, dtype=float)
    return ess(w) / len(w) if len(w) else float("nan")


def residual_soft_labels(model_conf, target, beta: float = 1.0, temperature: float = 1.0):
    """Protocol §10: ``lambda = T (logit(target) - logit(model))``, ``q = sigmoid(beta |lambda|)``."""
    lam = temperature * (logit(np.asarray(target), 1e-4) - logit(np.asarray(model_conf), 1e-4))
    q = 1.0 / (1.0 + np.exp(-beta * np.abs(lam)))
    orient = np.where(lam >= 0, "chosen=consequent", "chosen=real exception")
    return lam, q, orient
