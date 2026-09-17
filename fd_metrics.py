"""Metrics for functional-dependency compliance of generated tabular data.

Five metrics, per the Phase 1 plan:

1. fd_violation_rate            -- mistakes in the generated output
2. invalid_probability_mass     -- confidence the model puts on wrong values
3. violation_by_determinant_frequency
4. temperature_sweep            -- 1-3 plus malformed rate at each temperature
5. malformed_rate               -- from FDGReaT._legacy_sample(return_stats=True)

Metric 2 is the primary one. Metric 1 only reports something when the model
actually slips, which on a well-fit model is rare enough to be noise; metric 2
reads the distribution at the moment of choice, so it stays informative even at
a violation rate near zero, and it separates "right for the right reason" from
"right by luck".
"""

import math
from collections import defaultdict

import numpy as np
import pandas as pd
import torch

from fd_spec import canonicalize


# --------------------------------------------------------------------------
# Metric 1 -- FD violation rate
# --------------------------------------------------------------------------

def fd_violation_rate(df_gen, fdset, fd) -> dict:
    """Share of evaluated rows whose dependent value contradicts the mapping.

    Rows whose determinant was never seen in training are excluded and reported
    separately: they are a different failure mode, and folding them in would
    make the number uninterpretable.
    """
    mask, info = fdset.violations(df_gen, fd)
    n_eval = info["n_evaluated"]
    return {
        "violation_rate": (info["n_violations"] / n_eval) if n_eval else float("nan"),
        "n_violations": info["n_violations"],
        "n_evaluated": n_eval,
        "n_unseen_determinant": info["n_unseen_determinant"],
        "n_null_determinant": info["n_null_determinant"],
        "n_rows": info["n_rows"],
    }


# --------------------------------------------------------------------------
# Metric 2 -- invalid probability mass
# --------------------------------------------------------------------------

def _format_value(v) -> str:
    """Match GReaTDataset._format_value so prompts look like training text."""
    if isinstance(v, float) and float(v).is_integer():
        return str(int(v))
    return str(v).strip()


def build_ipm_prompt(row, fd, columns) -> str:
    """Serialize a row up to the dependent, in GReaT's "col is val, " format.

    Columns preceding the dependent are used as context; any determinant column
    that would fall after it is pulled in, since the FD is unanswerable without
    the determinant stated.
    """
    order = [c for c in columns if c != fd.dependent]
    cut = list(columns).index(fd.dependent) if fd.dependent in columns else len(order)
    prefix = [c for c in order[:cut]]
    for c in fd.determinant:
        if c not in prefix:
            prefix.append(c)
    parts = [f"{c} is {_format_value(row[c])}" for c in prefix]
    return ", ".join(parts) + f", {fd.dependent} is"


def _sample_domain(domain, mapping, max_domain, seed=42):
    """Reduce dom(A) to a scoreable subset when it is too large to score whole.

    Exact IPM teacher-forces every candidate value, so its cost is
    |dom(A)| x n_contexts. That is 400 forward passes for a 16-value domain and
    850,000 for a 108,735-value one -- days of GPU rather than seconds. When the
    domain exceeds max_domain, score against a fixed random subset instead,
    unioned with every value the FD's mapping actually points at (so each
    context's own correct answer is always present).

    The result is an approximation and is labelled as such: IPM_renorm over a
    sampled domain is NOT comparable to one computed over a full domain, since
    the denominator covers different values.
    """
    import random
    needed = {canonicalize(v) for v in mapping.values()}
    if len(needed) > max_domain:
        # Even the correct answers alone exceed the budget; keep a subset and
        # let per-context scoring skip contexts whose answer was dropped.
        needed = set(random.Random(seed).sample(sorted(needed, key=str), max_domain))
    rest = [v for v in domain if v not in needed]
    room = max(0, max_domain - len(needed))
    picked = random.Random(seed).sample(rest, min(room, len(rest))) if rest else []
    return sorted(needed | set(picked), key=lambda v: (isinstance(v, str), v))


@torch.no_grad()
def invalid_probability_mass(model, tokenizer, fdset, fd, contexts, columns,
                             mode="exact", device="cuda", batch_size=64,
                             max_domain=None) -> dict:
    """How much probability the model puts on wrong dependent values.

    Reports two numbers per context, averaged:
      IPM_raw    = 1 - P(correct)
                   mass anywhere else, including strings outside dom(A).
                   Moves when the model drifts off-domain entirely.
      IPM_renorm = 1 - P(correct) / sum_{v in dom(A)} P(v)
                   mass on the wrong *valid* values. Isolates the FD itself.

    mode="exact" teacher-forces each candidate's full token sequence.
    mode="first_token" is a cheap approximation and is ambiguous when two
    candidates share a first token -- collisions are reported, never hidden.
    """
    mapping = fdset.mappings[fd.id]
    full_domain = fdset.domain(fd)
    domain = full_domain
    sampled = False
    if max_domain and len(full_domain) > max_domain:
        domain = _sample_domain(full_domain, mapping, max_domain)
        sampled = True
        print(f"      dom({fd.dependent}) = {len(full_domain):,} values; "
              f"scoring IPM against a {len(domain):,}-value sample (approximate)")
    cand_strs = [f" {_format_value(v)}" for v in domain]

    model.eval()
    model.to(device)

    if mode == "first_token":
        return _ipm_first_token(model, tokenizer, fdset, fd, contexts, columns,
                                domain, cand_strs, mapping, device)

    cand_ids = [tokenizer(s, add_special_tokens=False)["input_ids"] for s in cand_strs]

    raw, renorm, n_skipped = [], [], 0
    per_key = defaultdict(list)

    for _, row in contexts.iterrows():
        key = fd.key(row)
        if key not in mapping:
            n_skipped += 1
            continue
        correct = canonicalize(mapping[key])
        try:
            correct_i = domain.index(correct)
        except ValueError:
            n_skipped += 1
            continue

        prompt = build_ipm_prompt(row, fd, columns)
        prompt_ids = tokenizer(prompt, add_special_tokens=False)["input_ids"]

        logps = []
        for start in range(0, len(cand_ids), batch_size):
            chunk = cand_ids[start:start + batch_size]
            seqs = [prompt_ids + c for c in chunk]
            width = max(len(s) for s in seqs)
            # Left-pad so every candidate's scored tokens stay aligned to the end.
            pad = tokenizer.eos_token_id or 0
            input_ids = torch.tensor(
                [[pad] * (width - len(s)) + s for s in seqs], device=device
            )
            attn = torch.tensor(
                [[0] * (width - len(s)) + [1] * len(s) for s in seqs], device=device
            )
            logits = model(input_ids=input_ids, attention_mask=attn).logits
            logprobs = torch.log_softmax(logits.float(), dim=-1)

            for i, c in enumerate(chunk):
                total = 0.0
                for j, tok in enumerate(c):
                    # position of tok in this padded row
                    pos = width - len(c) + j
                    total += logprobs[i, pos - 1, tok].item()
                logps.append(total)

        logps = np.array(logps, dtype=np.float64)
        p_correct = math.exp(logps[correct_i])
        p_domain = float(np.exp(logps).sum())

        ipm_raw = 1.0 - p_correct
        ipm_renorm = 1.0 - (p_correct / p_domain) if p_domain > 0 else float("nan")
        raw.append(ipm_raw)
        renorm.append(ipm_renorm)
        per_key[key].append((ipm_raw, ipm_renorm))

    return {
        "mode": "exact_sampled_domain" if sampled else "exact",
        "domain_sampled": sampled,
        "domain_size_full": len(full_domain),
        "approximation_note": (
            "dom(A) exceeded max_ipm_domain; IPM scored against a random subset "
            "that always includes the mapped correct values. IPM_renorm is not "
            "comparable to a full-domain figure."
        ) if sampled else None,
        "IPM_raw": float(np.mean(raw)) if raw else float("nan"),
        "IPM_renorm": float(np.mean(renorm)) if renorm else float("nan"),
        "IPM_raw_std": float(np.std(raw)) if raw else float("nan"),
        "status": _ipm_status(raw, n_skipped, len(mapping), len(contexts))[0],
        "unmeasurable_reason":
            _ipm_status(raw, n_skipped, len(mapping), len(contexts))[1],
        "n_contexts": len(raw),
        "n_skipped": n_skipped,
        "domain_size": len(domain),
        "per_key": {
            str(k): {"IPM_raw": float(np.mean([a for a, _ in v])),
                     "IPM_renorm": float(np.mean([b for _, b in v])),
                     "n": len(v)}
            for k, v in per_key.items()
        },
    }


def _ipm_status(raw, n_skipped, n_keys, n_contexts) -> tuple:
    """(status, reason) for an IPM result.

    A bare nan reaching a results table reads as a number someone can quote.
    `lng -> lat` produced one in all six business_licenses runs because every
    probe context had a determinant absent from the training mapping -- the
    determinant is a near-unique key, so there was nothing to score. That is
    an unmeasurable rule, not a measurement of zero.
    """
    if raw:
        return "ok", None
    return "unmeasurable", (
        f"none of the {n_contexts} probe contexts had a determinant value "
        f"present in the training mapping ({n_skipped} skipped; the mapping "
        f"holds {n_keys:,} keys). A determinant this close to unique has no "
        f"known-correct dependent to score against."
    )


@torch.no_grad()
def _ipm_first_token(model, tokenizer, fdset, fd, contexts, columns,
                     domain, cand_strs, mapping, device) -> dict:
    """One forward pass per context; sums next-token mass over wrong candidates.

    Two candidates sharing a first token (GPT-2 BPE gives " 9" and " 90" the
    same first piece) make this ambiguous. Collisions are detected and
    reported rather than quietly under-counted.
    """
    first_ids = [tokenizer(s, add_special_tokens=False)["input_ids"][0] for s in cand_strs]

    collisions = defaultdict(list)
    for v, t in zip(domain, first_ids):
        collisions[t].append(v)
    colliding = {int(t): vs for t, vs in collisions.items() if len(vs) > 1}

    raw, renorm, n_skipped = [], [], 0
    for _, row in contexts.iterrows():
        key = fd.key(row)
        if key not in mapping:
            n_skipped += 1
            continue
        correct = canonicalize(mapping[key])
        if correct not in domain:
            n_skipped += 1
            continue
        correct_tok = first_ids[domain.index(correct)]

        prompt = build_ipm_prompt(row, fd, columns)
        ids = torch.tensor(
            [tokenizer(prompt, add_special_tokens=False)["input_ids"]], device=device
        )
        probs = torch.softmax(model(input_ids=ids).logits[0, -1].float(), dim=-1)

        p_correct = probs[correct_tok].item()
        p_domain = probs[torch.tensor(sorted(set(first_ids)), device=device)].sum().item()
        raw.append(1.0 - p_correct)
        renorm.append(1.0 - p_correct / p_domain if p_domain > 0 else float("nan"))

    return {
        "mode": "first_token",
        "IPM_raw": float(np.mean(raw)) if raw else float("nan"),
        "IPM_renorm": float(np.mean(renorm)) if renorm else float("nan"),
        "status": _ipm_status(raw, n_skipped, len(mapping), len(contexts))[0],
        "unmeasurable_reason":
            _ipm_status(raw, n_skipped, len(mapping), len(contexts))[1],
        "n_contexts": len(raw),
        "n_skipped": n_skipped,
        "domain_size": len(domain),
        "first_token_collisions": colliding,
        "collision_warning": (
            f"{len(colliding)} first-token collision(s) in dom(A); "
            "IPM_first_token under-counts. Use mode='exact'."
        ) if colliding else None,
    }


# --------------------------------------------------------------------------
# Metric 3 -- violation rate by determinant frequency
# --------------------------------------------------------------------------

def bucket_label(n, buckets) -> str:
    """`buckets` [1,10,100,1000] -> '1-10', '11-100', '101-1000', '>1000'."""
    if n <= 0:
        return "unseen"
    lo = buckets[0]
    for hi in buckets[1:]:
        if n <= hi:
            return f"{lo}-{hi}"
        lo = hi + 1
    return f">{buckets[-1]}"


def violation_by_determinant_frequency(df_gen, fdset, fd, train_support,
                                       buckets=(1, 10, 100, 1000),
                                       ipm_per_key=None) -> dict:
    """Violation rate (and IPM, when supplied) per training-frequency bucket.

    `train_support` maps determinant key -> count in the training split. It
    must be counted on the rows the model actually trained on; counts from a
    larger source shift every value into a higher bucket and empty the rare
    buckets this metric exists to measure.

    NOTE ON SOURCES. The two figures per bucket do not come from the same
    rows. `violations`/`n` count GENERATED rows, while `IPM_test_prompts`
    averages held-out REAL rows -- IPM is measured by probing the model on
    real inputs, never on its own output. The bucketing is identical, so the
    grouping is comparable, but 3/2047 and an IPM figure beside it are not two
    views of the same 2047 rows. The key is named accordingly so a reader of
    metrics.json cannot mistake them.
    """
    buckets = list(buckets)
    mask, _ = fdset.violations(df_gen, fd)
    keys = fdset._keys(df_gen, fd)

    agg = defaultdict(lambda: {"n": 0, "violations": 0, "keys": set()})
    for idx, key in keys.items():
        if key not in fdset.mappings[fd.id] or any(v is None for v in key):
            continue
        b = bucket_label(train_support.get(key, 0), buckets)
        agg[b]["n"] += 1
        agg[b]["violations"] += int(bool(mask.get(idx, False)))
        agg[b]["keys"].add(key)

    ipm_by_bucket = {}
    if ipm_per_key:
        tmp = defaultdict(list)
        for k_str, vals in ipm_per_key.items():
            for key, sup in train_support.items():
                if str(key) == k_str:
                    tmp[bucket_label(sup, buckets)].append(vals["IPM_raw"])  # from test prompts
                    break
        ipm_by_bucket = {b: float(np.mean(v)) for b, v in tmp.items()}

    out = {}
    for b, d in agg.items():
        out[b] = {
            "n": d["n"],
            "violations": d["violations"],
            "violation_rate": d["violations"] / d["n"] if d["n"] else float("nan"),
            "n_distinct_keys": len(d["keys"]),
        }
        if b in ipm_by_bucket:
            # Named to make the different source explicit: this averages
            # held-out real prompts, not the generated rows counted above.
            out[b]["IPM_test_prompts"] = ipm_by_bucket[b]
    return out


# --------------------------------------------------------------------------
# Metric 5 -- malformed rate (from sampling stats)
# --------------------------------------------------------------------------

def malformed_summary(stats) -> dict:
    """Reported on its own; never folded into the violation rate."""
    return {
        "malformed_rate": stats.get("malformed_rate", float("nan")),
        "generated_total": stats.get("generated_total", 0),
        "kept": stats.get("kept", 0),
        "drop_placeholder": stats.get("drop_placeholder", 0),
        "drop_all_nan": stats.get("drop_all_nan", 0),
        "drop_nan_flag": stats.get("drop_nan_flag", 0),
        "drop_numeric_coercion": stats.get("drop_numeric_coercion", 0),
        "batches": stats.get("batches", 0),
    }


# --------------------------------------------------------------------------
# Fidelity -- per-column marginals and pairwise correlation
# --------------------------------------------------------------------------

def marginal_distance(df_real, df_gen, categorical_columns=None) -> dict:
    """Total-variation distance for categorical columns, KS for continuous.

    A damage check, not an FD metric: forcing FD compliance while wrecking the
    marginals would be a bad trade, and this is what catches that.
    """
    from scipy.stats import ks_2samp

    if categorical_columns is None:
        categorical_columns = df_real.select_dtypes(include=["object"]).columns.tolist()

    out = {}
    for col in df_real.columns:
        if col not in df_gen.columns:
            continue
        if col in categorical_columns:
            p = df_real[col].astype(str).value_counts(normalize=True)
            q = df_gen[col].astype(str).value_counts(normalize=True)
            idx = p.index.union(q.index)
            tv = 0.5 * float((p.reindex(idx, fill_value=0) - q.reindex(idx, fill_value=0)).abs().sum())
            out[col] = {"type": "categorical", "tv_distance": tv}
        else:
            a = pd.to_numeric(df_real[col], errors="coerce").dropna()
            b = pd.to_numeric(df_gen[col], errors="coerce").dropna()
            if len(a) and len(b):
                out[col] = {"type": "continuous", "ks_statistic": float(ks_2samp(a, b).statistic)}
    numeric = [v.get("tv_distance", v.get("ks_statistic")) for v in out.values()]
    out["_mean"] = float(np.mean(numeric)) if numeric else float("nan")
    return out


def correlation_delta(df_real, df_gen) -> dict:
    """Mean absolute difference between the two combined correlation matrices.

    create_combined_correlation_matrix assembles its blocks in type order, so
    the result is NOT indexed by df.columns -- both matrices are reindexed to a
    common column order before comparison (blocker C.2).
    """
    from feature_correlation import create_combined_correlation_matrix

    m_real = create_combined_correlation_matrix(df_real)
    m_gen = create_combined_correlation_matrix(df_gen)

    cols = [c for c in df_real.columns if c in m_real.columns and c in m_gen.columns]
    m_real = m_real.reindex(index=cols, columns=cols)
    m_gen = m_gen.reindex(index=cols, columns=cols)

    diff = (m_real - m_gen).abs()
    return {
        "mean_abs_corr_delta": float(np.nanmean(diff.values)),
        "max_abs_corr_delta": float(np.nanmax(diff.values)),
        "n_columns_compared": len(cols),
    }
