"""
retabsyn_calibration.py -- drop-in additions for a "calibration DPO" stage on top of ReTabSyn.

Put this file next to DPOFeatureAndTarget.py / DPOUtils.py (repo pins trl==0.13.0, be-great==0.0.9).
Nothing in ReTabSyn is deleted; this adds:

  * build_calibration_pairs(...)   rule-guided, two-sided pairs with a per-pair soft label
                                   q = sigmoid(beta * |lambda|)  (lambda = needed log-odds shift)
  * SoftPreferenceCollator         passes 'pref_prob' through TRL's PreferenceCollator
  * CalibratedDPOPositiveTrainer   ReTabSyn's DPO-Positive loss with per-pair soft labels:
        loss = -q*log s(beta*m) - (1-q)*log s(-beta*m) + lambda_reg*relu(ref_c - pol_c)
    pairs without a soft label (q = 1.0) are ordinary ReTabSyn pairs.
  * sample_with_order(...)         samples with be_great and also returns the generated
                                   text, so you can see the ORDER in which columns were written.

Serialization note (checked against TRL 0.13 `tokenize_row`, which tokenizes prompt and
completion separately and concatenates the ids): ReTabSyn's current Type I pairs are
'...native-country is United-States' + 'income is >50K', i.e. NO ', ' at the junction,
a token sequence GReaT never saw in training (', income is ...'). Here the prompt ends
with ',' and the completion starts with ' col is ...', which reproduces GReaT's own
tokenization. Verify once with:  tok.convert_ids_to_tokens(prompt_ids + chosen_ids).
"""
from __future__ import annotations

import math
import random

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from trl.trainer.dpo_trainer import PreferenceCollator

from DPOUtils import DPOPositiveTrainer   # ReTabSyn's trainer (adds the DPOP penalty)


# ---------------------------------------------------------------- serialization
def _fmt(val):
    """Same numeric formatting ReTabSyn uses when it writes pairs."""
    if isinstance(val, (float, np.floating)):
        val = round(float(val), 4)
        if val == int(val):
            val = int(val)
    elif isinstance(val, (int, np.integer)):
        val = int(val)
    return val


def serialize_pair(row: pd.Series, target_col: str, chosen_val, rejected_val, rng: random.Random):
    """Context = all other columns in a random order (as in GReaT training); target column LAST."""
    ctx = [c for c in row.index if c != target_col]
    rng.shuffle(ctx)
    prompt = ", ".join(f"{c} is {_fmt(row[c])}" for c in ctx) + ","
    return dict(prompt=prompt,
                chosen=f" {target_col} is {_fmt(chosen_val)}",
                rejected=f" {target_col} is {_fmt(rejected_val)}")


# ------------------------------------------------------------- pair construction
def build_calibration_pairs(train: pd.DataFrame, itemizer, vocab, rules, lambdas, beta=1.0,
                            combine="sum", lam_cap=3.0, max_pairs_per_item=400, min_abs_lambda=0.05, seed=0):
    """
    train    : REAL training rows (raw columns, same frame the generator was trained on).
    itemizer : the fitted assoc_audit.Itemizer (same bins as the audit!).
    rules    : validated SOFT target rules (assoc_audit.Rule objects).
    lambdas  : needed shift of the consequent's conditional log-odds, one per rule.
               Recommended: the lambdas returned by assoc_audit.rake() run on samples of the
               CURRENT model (joint solution, overlaps already accounted for) -> combine="sum".
               If you instead use per-rule gaps lambda_k = T*(logit t_k - logit s_k), use
               combine="max" (largest |lambda| wins) -- summing them would double count overlaps.
    lambda > 0 : chosen = real row WITH the consequent b; rejected = same row with an exception
                 value b' observed in the same rule region.
    lambda < 0 : chosen = a REAL EXCEPTION row (value b' != b); rejected = same row with b.
    pref_prob = sigmoid(beta*|lambda_row|): the DPO population optimum then moves
    log pi(b|x) - log pi(b'|x) by exactly |lambda_row| relative to the reference model.
    """
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    oh = itemizer.onehot(train, vocab)
    items = itemizer.item_frame(train)

    def region(rule):
        a = np.ones(len(train), dtype=bool)
        for it in rule.lhs:
            a &= oh[it].to_numpy()
        return a

    per_item = {}            # rhs item -> (lambda per row, index of the dominant rule per row)
    regions = []
    for k, (r, lam) in enumerate(zip(rules, lambdas)):
        a = region(r)
        regions.append(a)
        if not np.isfinite(lam):
            continue
        acc, dom = per_item.setdefault(r.rhs, (np.zeros(len(train)), -np.ones(len(train), dtype=int)))
        if combine == "sum":
            acc[a] += lam
        else:                                            # "max": keep the largest-magnitude lambda
            upd = a & (np.abs(lam) > np.abs(acc))
            acc[upd] = lam
        bigger = a & ((dom < 0) | (np.abs(lam) > np.abs(np.array([lambdas[d] if d >= 0 else 0 for d in dom]))))
        dom[bigger] = k

    pairs = []
    for rhs, (lam_row, dom) in per_item.items():
        lam_row = np.clip(lam_row, -lam_cap, lam_cap)    # guard against noisy / extreme gaps
        col = rhs.split("=", 1)[0]
        has_b = items[col].to_numpy() == rhs
        cand = np.flatnonzero((np.abs(lam_row) >= min_abs_lambda) & np.where(lam_row > 0, has_b, ~has_b))
        if len(cand) > max_pairs_per_item:
            cand = nrng.choice(cand, size=max_pairs_per_item, replace=False)
        for i in cand:
            row, lam, a = train.iloc[i], lam_row[i], regions[dom[i]]
            if lam > 0:                                  # push TOWARDS the consequent
                pool = train.loc[a & ~has_b, col].to_numpy()          # exceptions in this region
                if len(pool) == 0:
                    pool = train.loc[~has_b, col].to_numpy()
                chosen, rejected = row[col], nrng.choice(pool)
            else:                                        # push TOWARDS legitimate exceptions
                pool = train.loc[a & has_b, col].to_numpy()           # consequent values (numeric bins!)
                if len(pool) == 0:
                    pool = train.loc[has_b, col].to_numpy()
                chosen, rejected = row[col], nrng.choice(pool)
            p = serialize_pair(row, col, chosen, rejected, rng)
            p.update(pref_prob=float(1.0 / (1.0 + math.exp(-beta * abs(lam)))), rule_item=rhs,
                     lam=float(lam))
            pairs.append(p)
    return pairs


# ------------------------------------------------------------ trainer + collator
class SoftPreferenceCollator(PreferenceCollator):
    def torch_call(self, examples):
        out = super().torch_call(examples)
        if "pref_prob" in examples[0]:
            out["pref_prob"] = torch.tensor([float(e["pref_prob"]) for e in examples])
        return out


class CalibratedDPOPositiveTrainer(DPOPositiveTrainer):
    """ReTabSyn's DPO-Positive with an optional per-pair soft label 'pref_prob'.
    Use beta=1.0 for the calibration stage: at the optimum beta cancels (q was built with the
    same beta), and q is then a well-separated number instead of ~0.5 (beta=0.1)."""

    def _set_signature_columns_if_needed(self):
        super()._set_signature_columns_if_needed()
        if "pref_prob" not in self._signature_columns:          # keep the column through Trainer
            self._signature_columns = list(self._signature_columns) + ["pref_prob"]

    def get_batch_loss_metrics(self, model, batch, train_eval="train"):
        self._q = batch.get("pref_prob", None)
        return super().get_batch_loss_metrics(model, batch, train_eval)

    def dpo_loss(self, policy_chosen_logps, policy_rejected_logps,
                 reference_chosen_logps, reference_rejected_logps):
        q = getattr(self, "_q", None)
        if q is None:                                            # ordinary ReTabSyn behaviour
            return super().dpo_loss(policy_chosen_logps, policy_rejected_logps,
                                    reference_chosen_logps, reference_rejected_logps)
        dev = self.accelerator.device
        pc, pr = policy_chosen_logps.to(dev), policy_rejected_logps.to(dev)
        rc, rr = reference_chosen_logps.to(dev), reference_rejected_logps.to(dev)
        m = (pc - pr) - (rc - rr)
        q = q.to(dev, dtype=m.dtype)
        losses = -q * F.logsigmoid(self.beta * m) - (1 - q) * F.logsigmoid(-self.beta * m)
        losses = losses + self.lambda_reg * torch.relu(rc - pc)   # DPOP term, as in ReTabSyn
        return losses, self.beta * (pc - rc).detach(), self.beta * (pr - rr).detach()


# ------------------------------------------------------- sampling with order log
def sample_with_order(great_model, n_samples, temperature=1.0, max_length=200, k=100, device="cuda"):
    """Calls GReaT's legacy sampler but also captures the generated text, then re-parses it
    ourselves so every returned row comes with the column ORDER it was written in."""
    import be_great.great as gg
    texts = []
    orig = gg._convert_text_to_tabular_data

    def spy(text, columns):
        texts.extend(text)
        return orig(text, columns)

    gg._convert_text_to_tabular_data = spy
    try:
        great_model.sample(n_samples=n_samples, temperature=temperature, k=k,
                           max_length=max_length, device=device)
    finally:
        gg._convert_text_to_tabular_data = orig
    rows, orders = [], []
    cols = list(great_model.columns)
    for t in texts:                                  # same parsing rule as be_great
        rec, order = {}, []
        for f in t.split(","):
            parts = f.strip().split(" is ")
            if len(parts) >= 2 and parts[0] in cols and parts[0] not in rec:
                rec[parts[0]] = parts[1]
                order.append(parts[0])
        if len(rec) == len(cols):
            rows.append(rec)
            orders.append(order)
    df = pd.DataFrame(rows, columns=cols)
    for c in great_model.num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    keep = df[great_model.num_cols].notna().all(axis=1).to_numpy()
    return df[keep].reset_index(drop=True), [o for o, k_ in zip(orders, keep) if k_]


def written_after(order, consequent_col, lhs_cols):
    """True if the consequent column was generated after ALL its LHS columns."""
    pos = {c: i for i, c in enumerate(order)}
    return all(pos[consequent_col] > pos[c] for c in lhs_cols)
