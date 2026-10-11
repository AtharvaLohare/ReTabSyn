"""
assoc_audit.py -- Calibrated association-rule audit for tabular synthetic data.

What it does (all on the TRANSACTION view; the generator itself is untouched):
  1. Split real data like ReTabSyn (80/20 train/test), sub-sample N training rows,
     split them 50/50 into a MINING half and a VALIDATION half.
  2. Turn rows into transactions: each "column=value" is an item; numeric columns
     are quantile-binned with edges fitted on the N training rows only
     (point masses such as capital-gain=0 get their own item).
  3. Mine candidate rules on the mining half (FP-growth, LHS <= 2, consequent not
     the label, lift/productivity filters), then validate them on the held-out
     half with one-sided Fisher exact tests + Holm (or BH) correction.
     Also finds statistically supported FORBIDDEN item pairs.
  4. Measures, for any synthetic table, rule confidences and calibration
     metrics against the untouched TEST split (support-weighted error, signed
     "association exaggeration", exception-retention ratio, hardening rate).
  5. Baselines that need no training: hard filtering of forbidden pairs, and
     soft calibration by raking (IPF) + rejection sampling, with acceptance rate.
  6. Residual soft labels for a calibration-DPO stage:
         lambda_k = T * (logit(target_k) - logit(model_conf_k)),  q_k = sigmoid(beta*|lambda_k|).

Run `python assoc_audit.py --demo` to exercise everything on Adult with a tiny
stand-in generator (NOT GReaT -- it only tests the pipeline).
For real use: load your GReaT / ReTabSyn CSVs and call `audit_tables(...)`.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from sklearn.model_selection import train_test_split
from statsmodels.stats.multitest import multipletests

ADULT_COLUMNS = ["age", "workclass", "fnlwgt", "education", "education-num", "marital-status",
                 "occupation", "relationship", "race", "sex", "capital-gain", "capital-loss",
                 "hours-per-week", "native-country", "income"]
ADULT_NUMERIC = ["age", "fnlwgt", "education-num", "capital-gain", "capital-loss", "hours-per-week"]
ADULT_LABEL = "income"


# --------------------------------------------------------------------------- data
def load_adult(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, header=None, names=ADULT_COLUMNS, skipinitialspace=True, na_values=["?"])
    df = df.dropna().reset_index(drop=True)          # ReTabSyn drops rows with missing values
    df["income"] = df["income"].str.replace(".", "", regex=False).str.strip()
    return df


def make_splits(df: pd.DataFrame, n_train=1000, test_idx=0, seed=0):
    """ReTabSyn-style split: train_test_split(test_size=0.2, random_state=42+test_idx);
    then N training rows; then a 50/50 mining/validation split of those N rows."""
    train_full, test = train_test_split(df, test_size=0.2, random_state=42 + test_idx)
    train = train_full.sample(n=n_train, random_state=seed).reset_index(drop=True)
    mine, val = train_test_split(train, test_size=0.5, random_state=seed)
    return train, mine.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


# ------------------------------------------------------------------- transactions
class Itemizer:
    """Row -> set of 'column=value' items. Bin edges are fitted on training rows only."""

    def __init__(self, numeric_cols, n_bins=5, exclude=("fnlwgt", "education-num")):
        # fnlwgt: census sampling weight (not a substantive attribute) -> only adds tests.
        # education-num: exact 1:1 recoding of education -> only adds deterministic rules,
        # and after binning it creates FAKE soft rules (e.g. edu-num in [10,13) -> Some-college).
        self.numeric_cols = list(numeric_cols)
        self.n_bins = n_bins
        self.exclude = set(exclude)

    def fit(self, df: pd.DataFrame):
        self.cols = [c for c in df.columns if c not in self.exclude]
        self.spec = {}
        for c in self.cols:
            if c not in self.numeric_cols:
                continue
            x = df[c].astype(float).to_numpy()
            vals, cnts = np.unique(x, return_counts=True)
            mode, share = vals[cnts.argmax()], cnts.max() / len(x)
            if share >= 1.0 / self.n_bins:               # point mass -> its own item
                rest = x[x != mode]
                nb = max(1, self.n_bins - 1)
            else:
                mode, rest, nb = None, x, self.n_bins
            if len(rest) >= nb * 5 and nb > 1:
                inner = np.unique(np.quantile(rest, np.linspace(0, 1, nb + 1))[1:-1])
            else:
                inner = np.array([])
            labels = self._labels(c, inner)
            self.spec[c] = dict(mode=mode, inner=inner, labels=labels)
        return self

    @staticmethod
    def _labels(c, inner):
        if len(inner) == 0:
            return [f"{c}=any"]
        labs = [f"{c}=<{inner[0]:g}"]
        labs += [f"{c}=[{a:g},{b:g})" for a, b in zip(inner[:-1], inner[1:])]
        labs += [f"{c}=>={inner[-1]:g}"]
        return labs

    def item_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        """One label per (row, column)."""
        out = {}
        for c in self.cols:
            if c in self.spec:
                s = self.spec[c]
                x = pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
                k = np.searchsorted(s["inner"], x, side="right")
                lab = np.array(s["labels"], dtype=object)[np.clip(k, 0, len(s["labels"]) - 1)]
                if s["mode"] is not None:
                    lab = np.where(x == s["mode"], f"{c}={s['mode']:g}", lab)
                lab = np.where(np.isnan(x), f"{c}=NA", lab)
                out[c] = lab
            else:
                out[c] = (c + "=" + df[c].astype(str).str.strip()).to_numpy()
        return pd.DataFrame(out)

    def onehot(self, df: pd.DataFrame, vocab=None) -> pd.DataFrame:
        items = self.item_frame(df)
        oh = pd.get_dummies(items, prefix="", prefix_sep="").astype(bool)
        oh = oh.T.groupby(level=0).any().T                  # merge duplicate names, if any
        if vocab is not None:
            oov = [c for c in oh.columns if c not in vocab]
            oh = oh.reindex(columns=vocab, fill_value=False)
            oh.attrs["oov_items"] = oov
        return oh


def item_column(item: str) -> str:
    """Every item is 'column=value' ('age=<26', 'income=<=50K'), so split on the FIRST '='."""
    return item.split("=", 1)[0]


# ------------------------------------------------------------------------ mining
@dataclass
class Rule:
    lhs: tuple
    rhs: str
    stats: dict = field(default_factory=dict)

    def name(self):
        return "{" + ", ".join(self.lhs) + "} -> {" + self.rhs + "}"


def _counts(oh: pd.DataFrame, lhs, rhs):
    a = np.ones(len(oh), dtype=bool)
    for it in lhs:
        a &= oh[it].to_numpy() if it in oh else np.zeros(len(oh), bool)
    b = oh[rhs].to_numpy() if rhs in oh else np.zeros(len(oh), bool)
    return int(a.sum()), int((a & b).sum()), int(b.sum()), len(oh)


def mine_candidates(oh_mine, label_col, min_support=0.02, max_lhs=2, min_conf=0.5,
                    min_lift=1.2, min_improvement=0.02, explore_alpha=0.05):
    from mlxtend.frequent_patterns import fpgrowth
    fi = fpgrowth(oh_mine, min_support=min_support, use_colnames=True, max_len=max_lhs + 1)
    supp = {frozenset(s): float(v) for s, v in zip(fi["itemsets"], fi["support"])}
    n = len(oh_mine)
    out = []
    for s, v in supp.items():
        if len(s) < 2:
            continue
        for c in s:
            if item_column(c) == label_col:
                continue                                      # consequent must be a non-label item
            lhs = s - {c}
            conf = v / supp[lhs]
            lift = conf / supp[frozenset([c])]
            if conf < min_conf or lift < min_lift:
                continue
            productive = all(conf > supp[(lhs - {a}) | {c}] / supp[lhs - {a}] + min_improvement
                             for a in lhs) if len(lhs) >= 2 else True
            if not productive:
                continue
            nA, nAB, nB = round(supp[lhs] * n), round(v * n), round(supp[frozenset([c])] * n)
            p = fisher_exact([[nAB, nA - nAB], [nB - nAB, n - nA - nB + nAB]], alternative="greater")[1]
            if p > explore_alpha:
                continue
            out.append(Rule(tuple(sorted(lhs)), c, dict(conf_mine=conf, lift_mine=lift,
                                                         supp_mine=v, p_mine=p)))
    return out


def validate_rules(cands, oh_val, alpha=0.05, method="holm"):
    if not cands:
        return []
    pvals = []
    for r in cands:
        nA, nAB, nB, n = _counts(oh_val, r.lhs, r.rhs)
        p = fisher_exact([[nAB, nA - nAB], [nB - nAB, n - nA - nB + nAB]], alternative="greater")[1]
        r.stats.update(nA_val=nA, conf_val=(nAB / nA if nA else np.nan), p_val=p)
        pvals.append(p)
    keep = multipletests(pvals, alpha=alpha, method=method)[0]
    return [r for r, k in zip(cands, keep) if k]


def forbidden_pairs(oh_mine, oh_val, min_expected=5.0, alpha=0.05):
    """Item pairs (different columns) never seen together although independence predicts
    >= min_expected co-occurrences in the mining half; confirmed on the validation half
    with p = exp(-E_val) (Poisson zero-count test) + Holm."""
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
    return [dict(pair=(c[0], c[1]), E_mine=c[2], E_val=c[3], p=c[4]) for c, k in zip(cand, keep) if k]


def finalize_rules(rules, oh_train, hard_threshold=0.98):
    """Pooled target confidence on all N training rows + Wilson CI; hard/soft label."""
    for r in rules:
        nA, nAB, nB, n = _counts(oh_train, r.lhs, r.rhs)
        t = nAB / nA
        lo, hi = wilson(nAB, nA)
        r.stats.update(nA_train=nA, target=t, target_lo=lo, target_hi=hi,
                       kind=("hard" if t >= hard_threshold else "soft"))
    return rules


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def split_target_heldout(rules, seed=0, frac_target=0.6):
    """Group split by CONSEQUENT COLUMN so held-out rules are about other columns."""
    cols = sorted({item_column(r.rhs) for r in rules})
    rng = np.random.default_rng(seed)
    rng.shuffle(cols)
    k = max(1, int(round(frac_target * len(cols))))
    tcols = set(cols[:k]) if len(cols) > 1 else set(cols)
    tgt = [r for r in rules if item_column(r.rhs) in tcols]
    held = [r for r in rules if item_column(r.rhs) not in tcols]
    return tgt, held


# ---------------------------------------------------------------- measurement
def confidences(oh, rules):
    rows = []
    for r in rules:
        nA, nAB, nB, n = _counts(oh, r.lhs, r.rhs)
        rows.append(dict(rule=r.name(), nA=nA, conf=(nAB / nA if nA else np.nan),
                         suppA=nA / n, base=nB / n))
    return pd.DataFrame(rows)


def _logit(p, eps=1e-3):
    p = np.clip(p, eps, 1 - eps)
    return np.log(p) - np.log1p(-p)


def calibration_metrics(real: pd.DataFrame, syn: pd.DataFrame, soft_max=0.97, high_min=0.70):
    """real/syn = outputs of confidences() on the TEST table and a synthetic table."""
    ok = real["nA"].gt(0) & syn["nA"].gt(0)
    ct, cs = real.loc[ok, "conf"].to_numpy(), syn.loc[ok, "conf"].to_numpy()
    w, base = real.loc[ok, "suppA"].to_numpy(), real.loc[ok, "base"].to_numpy()
    err = cs - ct
    direction = np.sign(ct - base)                      # +1 for positive associations
    soft = (ct <= soft_max) & (ct >= high_min)          # rules where "exceptions" are meaningful
    X = np.c_[np.ones(ok.sum()), _logit(ct)]
    W = np.diag(w)
    beta = np.linalg.lstsq(np.sqrt(W) @ X, np.sqrt(W) @ _logit(cs), rcond=None)[0]
    return dict(
        n_rules=int(ok.sum()),
        wMAE=float(np.sum(w * np.abs(err)) / np.sum(w)),
        exaggeration=float(np.sum(w * err * direction) / np.sum(w)),   # >0: associations too strong
        exception_retention=float(np.median((1 - cs[soft]) / np.maximum(1 - ct[soft], 1e-9))) if soft.any() else np.nan,
        hardening_rate=float(np.mean(cs[soft] >= 0.99)) if soft.any() else np.nan,
        logit_slope=float(beta[1]),
        rules_missing_in_syn=int((~syn["nA"].gt(0)).sum()),
    )


def forbidden_violation_rate(oh, pairs):
    if not pairs:
        return np.nan
    bad = np.zeros(len(oh), dtype=bool)
    for p in pairs:
        a, b = p["pair"]
        if a in oh and b in oh:
            bad |= oh[a].to_numpy() & oh[b].to_numpy()
    return float(bad.mean())


# ------------------------------------------------------------------ baselines
def hard_filter_mask(oh, pairs, hard_rules=()):
    keep = np.ones(len(oh), dtype=bool)
    for p in pairs:
        a, b = p["pair"]
        if a in oh and b in oh:
            keep &= ~(oh[a].to_numpy() & oh[b].to_numpy())
    for r in hard_rules:                           # only zero-exception rules are enforced
        if r.stats.get("target", 0) < 1.0:
            continue
        a = np.ones(len(oh), dtype=bool)
        for it in r.lhs:
            a &= oh[it].to_numpy()
        keep &= ~(a & ~oh[r.rhs].to_numpy())
    return keep


def rake(oh, rules, targets, iters=200, tol=1e-4):
    """IPF/raking: inside each rule region A_k, rescale rows with/without the consequent
    so the weighted confidence equals target_k while keeping the region's total weight.
    Returns weights and the accumulated conditional log-odds tilt lambda_k per rule."""
    w = np.ones(len(oh))
    A = []
    for r in rules:
        a = np.ones(len(oh), dtype=bool)
        for it in r.lhs:
            a &= oh[it].to_numpy()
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


def rejection_sample(w, n_out, rng):
    """Accept row i with prob w_i / max(w). Returns accepted indices and acceptance rate."""
    acc = rng.random(len(w)) < (w / w.max())
    idx = np.flatnonzero(acc)[:n_out]
    return idx, float(acc.mean())


def prune_redundant(rules, oh, max_jaccard=0.8):
    """Greedy: prefer short LHS and large support; drop a rule whose region overlaps an
    already-kept rule with the SAME consequent by Jaccard > max_jaccard."""
    regions = {}
    kept = []
    for r in sorted(rules, key=lambda r: (len(r.lhs), -r.stats.get("nA_train", 0))):
        a = np.ones(len(oh), dtype=bool)
        for it in r.lhs:
            a &= oh[it].to_numpy()
        ok = True
        for r2, a2 in regions.get(r.rhs, []):
            inter, union = (a & a2).sum(), (a | a2).sum()
            if union and inter / union > max_jaccard:
                ok = False
                break
        if ok:
            kept.append(r)
            regions.setdefault(r.rhs, []).append((r, a))
    return kept


def importance_resample(w, n_out, rng):
    """Draw n_out rows with replacement, P(i) proportional to w_i. Returns indices and duplicate share."""
    idx = rng.choice(len(w), size=n_out, replace=True, p=w / w.sum())
    return idx, 1.0 - len(np.unique(idx)) / n_out


# ------------------------------------------------- DPO calibration-stage labels
def residual_soft_labels(model_conf, target, beta=1.0, temperature=1.0):
    """lambda = T*(logit(target) - logit(model_conf)) is the shift in the model's
    conditional log-odds needed so that samples drawn at temperature T hit the target.
    The DPO population optimum with soft label q = sigmoid(beta*|lambda|) shifts the
    log-odds by exactly |lambda| (chosen = the value whose probability must go UP)."""
    lam = temperature * (_logit(np.asarray(target), 1e-4) - _logit(np.asarray(model_conf), 1e-4))
    q = 1.0 / (1.0 + np.exp(-beta * np.abs(lam)))
    orient = np.where(lam >= 0, "chosen=consequent", "chosen=real exception")
    return lam, q, orient


# ----------------------------------------------------------------------- plots
def plot_calibration(results: dict, out_png: str, title=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(results)
    fig, axes = plt.subplots(1, n, figsize=(3.6 * n, 3.8), sharex=True, sharey=True)
    axes = np.atleast_1d(axes)
    for ax, (name, d) in zip(axes, results.items()):
        real, syns, kinds = d["real"], d["syn"], d["kind"]
        cs = np.nanmean(np.vstack([s["conf"].to_numpy() for s in syns]), 0)
        for kind, col in (("soft", "tab:blue"), ("hard", "tab:gray"), ("held-out", "tab:orange")):
            m = kinds == kind
            ax.scatter(real["conf"][m], cs[m], s=8 + 400 * real["suppA"][m], alpha=.6, c=col, label=kind)
        ax.plot([0, 1], [0, 1], "k--", lw=.8)
        ax.set_title(name, fontsize=9)
        ax.set_xlabel("real confidence (test)")
    axes[0].set_ylabel("synthetic confidence")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


# ------------------------------------------------- stand-in generator (demo only)
class TinyARGenerator:
    """Autoregressive categorical model on itemized columns, <=2 parents per column,
    additive smoothing. ONLY a stand-in to test the audit pipeline -- it is NOT GReaT."""

    def fit(self, items: pd.DataFrame, alpha=0.5, max_parents=2):
        self.cols = list(items.columns)
        self.alpha = alpha
        X = {c: items[c].astype("category") for c in self.cols}
        self.levels = {c: list(X[c].cat.categories) for c in self.cols}
        codes = {c: X[c].cat.codes.to_numpy() for c in self.cols}
        self.parents, self.cpt = {}, {}
        for j, c in enumerate(self.cols):
            prev = self.cols[:j]
            mi = sorted(((self._mi(codes[p], codes[c]), p) for p in prev), reverse=True)
            par = [p for _, p in mi[:max_parents]]
            self.parents[c] = par
            K = len(self.levels[c])
            key = self._key(codes, par)
            tab = {}
            for kk, v in zip(key, codes[c]):
                tab.setdefault(kk, np.zeros(K))[v] += 1
            prior = np.bincount(codes[c], minlength=K) + alpha
            self.cpt[c] = (tab, prior / prior.sum())
        return self

    @staticmethod
    def _key(codes, par):
        if not par:
            return np.zeros(len(next(iter(codes.values()))), dtype=np.int64)
        k = np.zeros(len(codes[par[0]]), dtype=np.int64)
        for p in par:
            k = k * 1000 + codes[p].astype(np.int64)
        return k

    @staticmethod
    def _mi(x, y):
        tab = pd.crosstab(x, y).to_numpy().astype(float)
        p = tab / tab.sum()
        px, py = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
        nz = p > 0
        return float((p[nz] * np.log(p[nz] / (px @ py)[nz])).sum())

    def sample(self, n, temperature=1.0, rng=None):
        rng = rng or np.random.default_rng()
        codes = {}
        for c in self.cols:
            tab, prior = self.cpt[c]
            key = self._key(codes, self.parents[c]) if self.parents[c] else np.zeros(n, np.int64)
            out = np.empty(n, dtype=np.int64)
            for kk in np.unique(key):
                idx = np.flatnonzero(key == kk)
                cnt = tab.get(kk)
                p = (cnt + self.alpha * len(prior) * prior) if cnt is not None else prior.copy()
                p = p / p.sum()
                p = p ** (1.0 / temperature)
                p /= p.sum()
                out[idx] = rng.choice(len(p), size=len(idx), p=p)
            codes[c] = out
        return pd.DataFrame({c: np.array(self.levels[c], dtype=object)[codes[c]] for c in self.cols})


def items_to_rows(items: pd.DataFrame, train: pd.DataFrame, itz: Itemizer, rng):
    """Map item labels back to raw-looking rows (numeric: draw a training value from the bin)."""
    out = {}
    tr_items = itz.item_frame(train)
    for c in items.columns:
        if c in itz.spec:
            vals = np.empty(len(items), dtype=float)
            for lab in items[c].unique():
                pool = train[c].to_numpy()[tr_items[c].to_numpy() == lab]
                m = items[c].to_numpy() == lab
                vals[m] = rng.choice(pool, size=m.sum()) if len(pool) else np.nan
            out[c] = vals
        else:
            out[c] = items[c].str.split("=", n=1).str[1].to_numpy()
    return pd.DataFrame(out)


# -------------------------------------------------------------------- pipeline
def build_rule_sets(train, mine, val, numeric_cols, label_col, n_bins=5, min_support=0.02,
                    method="holm", seed=0):
    itz = Itemizer(numeric_cols, n_bins=n_bins).fit(train)
    vocab = list(itz.onehot(train).columns)
    oh_tr, oh_mi, oh_va = (itz.onehot(d, vocab) for d in (train, mine, val))
    cands = mine_candidates(oh_mi, label_col, min_support=min_support)
    validated = finalize_rules(validate_rules(cands, oh_va, method=method), oh_tr)
    forb = forbidden_pairs(oh_mi, oh_va)
    soft_all = [r for r in validated if r.stats["kind"] == "soft"]
    soft = prune_redundant(soft_all, oh_tr)
    hard = [r for r in validated if r.stats["kind"] == "hard"]
    target, heldout = split_target_heldout(soft, seed=seed)
    return dict(itemizer=itz, vocab=vocab, n_candidates=len(cands), validated=validated,
                soft_all=soft_all, soft=soft, hard=hard, target=target, heldout=heldout, forbidden=forb)


def audit_tables(rs, test, tables: dict, out_dir="audit_out", title=""):
    """tables: {method_name: [df_seed0, df_seed1, ...]} of synthetic rows (raw columns)."""
    os.makedirs(out_dir, exist_ok=True)
    itz, vocab = rs["itemizer"], rs["vocab"]
    oh_te = itz.onehot(test, vocab)
    groups = {"target": rs["target"], "held-out": rs["heldout"], "hard": rs["hard"]}
    rows, plot_data = [], {}
    all_rules = rs["target"] + rs["heldout"] + rs["hard"]
    kinds = np.array(["soft"] * len(rs["target"]) + ["held-out"] * len(rs["heldout"]) + ["hard"] * len(rs["hard"]))
    real_all = confidences(oh_te, all_rules)
    for name, dfs in tables.items():
        syn_all = []
        for s, df in enumerate(dfs):
            oh = itz.onehot(df, vocab)
            syn_all.append(confidences(oh, all_rules))
            for g, rules in groups.items():
                if not rules:
                    continue
                m = calibration_metrics(confidences(oh_te, rules), confidences(oh, rules))
                rows.append(dict(method=name, seed=s, rules=g, **m))
            rows.append(dict(method=name, seed=s, rules="forbidden",
                             violation_rate=forbidden_violation_rate(oh, rs["forbidden"]),
                             oov_items=len(oh.attrs.get("oov_items", []))))
        plot_data[name] = dict(real=real_all, syn=syn_all, kind=kinds)
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(out_dir, "calibration_metrics.csv"), index=False)
    plot_calibration(plot_data, os.path.join(out_dir, "calibration_scatter.png"), title)
    return res


def demo(path, n_train=1000, seed=0, out_dir="audit_out"):
    rng = np.random.default_rng(seed)
    df = load_adult(path)
    train, mine, val, test = make_splits(df, n_train=n_train, seed=seed)
    rs = build_rule_sets(train, mine, val, ADULT_NUMERIC, ADULT_LABEL, seed=seed)
    print(f"rows: train={len(train)} (mine={len(mine)}, val={len(val)}), test={len(test)}")
    print(f"candidates from mining half: {rs['n_candidates']}; validated (Holm): {len(rs['validated'])} "
          f"= {len(rs['hard'])} hard + {len(rs['soft_all'])} soft "
          f"({len(rs['soft'])} after redundancy pruning); forbidden pairs: {len(rs['forbidden'])}")
    print(f"soft split by consequent column: {len(rs['target'])} target / {len(rs['heldout'])} held-out")
    oh_te = rs["itemizer"].onehot(test, rs["vocab"])
    print("\nlargest-support soft rules (target = confidence in the 1000 training rows; test = untouched test split)")
    for r in sorted(rs["soft"], key=lambda r: -r.stats["nA_train"])[:8]:
        nA, nAB, _, _ = _counts(oh_te, r.lhs, r.rhs)
        print(f"  {r.name():64s} target={r.stats['target']:.3f} "
              f"[{r.stats['target_lo']:.2f},{r.stats['target_hi']:.2f}]  test={nAB / nA:.3f}")
    print("\nexample forbidden pairs (zero co-occurrence in both halves; E_val = expected count under independence)")
    for p in rs["forbidden"][:6]:
        a, b = p["pair"]
        print(f"  {a} & {b}  E_val={p['E_val']:.1f}  real test rate={(oh_te[a] & oh_te[b]).mean():.4%}")

    itz = rs["itemizer"]
    gen = TinyARGenerator().fit(itz.item_frame(train))
    tables = {"real-train (floor)": [train]}
    pools = {}
    for T in (1.0, 0.7):
        dfs = []
        for s in range(3):
            items = gen.sample(30000, temperature=T, rng=np.random.default_rng(100 + s))
            dfs.append(items_to_rows(items, train, itz, rng))
        pools[T] = dfs
        tables[f"stand-in T={T}"] = [d.head(10000) for d in dfs]

    # training-free baselines on the T=0.7 pools (30k generated rows each)
    tgt_targets = [r.stats["target"] for r in rs["target"]]
    hf, rj, ir, eff = [], [], [], []
    for d in pools[0.7]:
        oh = itz.onehot(d, rs["vocab"])
        keep = hard_filter_mask(oh, rs["forbidden"], rs["hard"])
        hf.append(d[keep].head(10000))
        w, lam, stuck = rake(oh, rs["target"], tgt_targets)
        idx, acc = rejection_sample(w, 10000, rng)
        rj.append(d.iloc[idx])
        idx2, dup = importance_resample(w, 10000, rng)
        ir.append(d.iloc[idx2])
        eff.append(dict(hard_filter_keep=float(keep.mean()), rake_reject_acceptance=acc,
                        rows_accepted_from_30k=len(idx), resample_duplicate_share=dup,
                        ess_fraction=float(w.sum() ** 2 / (w ** 2).sum() / len(w)),
                        rules_stuck=int(stuck.sum())))
    tables["T=0.7 + hard filter"] = hf
    tables["T=0.7 + rake+reject"] = rj
    tables["T=0.7 + rake+resample"] = ir
    res = audit_tables(rs, test, tables, out_dir, title="Adult, N=1000 -- PIPELINE TEST with a stand-in generator (not GReaT)")
    pd.DataFrame(eff).to_csv(os.path.join(out_dir, "filter_efficiency.csv"), index=False)

    # residual soft labels a calibration-DPO stage would use (model = stand-in sampled at T=1)
    oh1 = itz.onehot(pools[1.0][0], rs["vocab"])
    s = confidences(oh1, rs["target"])["conf"].to_numpy()
    t = np.array(tgt_targets)
    lam, q, orient = residual_soft_labels(s, t, beta=1.0, temperature=1.0)
    lab = pd.DataFrame(dict(rule=[r.name() for r in rs["target"]], target=t, model_conf=s,
                            lam=lam, q_beta1=q, orientation=orient))
    lab.to_csv(os.path.join(out_dir, "residual_soft_labels.csv"), index=False)

    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 20)
    cols = ["wMAE", "exaggeration", "exception_retention", "hardening_rate", "logit_slope"]
    summ = res[res.rules.isin(["target", "held-out"])].groupby(["rules", "method"])[cols].mean().round(3)
    print("\n", summ.to_string())
    fr = res[res.rules == "forbidden"].groupby("method")["violation_rate"].mean().round(4).to_dict()
    fr["real test"] = round(forbidden_violation_rate(oh_te, rs["forbidden"]), 4)
    print("\nforbidden-pair violation rate:", fr)
    print("\nfilter efficiency (T=0.7, 30k-row pools):", pd.DataFrame(eff).mean().round(3).to_dict())
    print("\nexample residual soft labels for a calibration-DPO stage (beta=1):")
    print(lab.reindex(lab.lam.abs().sort_values(ascending=False).index).head(6).round(3).to_string(index=False))
    with open(os.path.join(out_dir, "rules.json"), "w") as f:
        json.dump(dict(target=[(r.name(), r.stats["target"]) for r in rs["target"]],
                       heldout=[(r.name(), r.stats["target"]) for r in rs["heldout"]],
                       hard=[(r.name(), r.stats["target"]) for r in rs["hard"]],
                       forbidden=[p["pair"] for p in rs["forbidden"]]), f, indent=1)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--adult", default="data/adult-all.csv")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--n_train", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="audit_out")
    a = ap.parse_args()
    if a.demo:
        demo(a.adult, a.n_train, a.seed, a.out)
