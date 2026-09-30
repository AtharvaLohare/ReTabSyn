"""Planted-error tests for the FD metrics. Run: python tests/test_metrics.py

Every metric here was read and reasoned about, which is how the IPM padding bug
survived six runs: it was wrong in a way that reading did not reveal and nothing
ever contradicted. These tests plant a known fault and require the metric to
report exactly it -- k corrupted cells must come back as k violations, a mapping
pointed at the wrong value must drive IPM to ~1, two disjoint columns must give
a total-variation distance of 1.

No GPU and no trained model: IPM runs against a stub whose logits are built to
prefer one continuation, so the expected answer is known exactly.

pytest is not installed in the retabsyn environment, so this is a plain script:
each check raises AssertionError on failure and the summary at the end reports
how many passed.
"""

import os
import sys

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fd_metrics as M  # noqa: E402
from evaluate_fd import utility_sample  # noqa: E402
from fd_spec import FDSet  # noqa: E402

CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


# --------------------------------------------------------------------------
# Fixtures
# --------------------------------------------------------------------------

DEPT_BUDGET = {"Physics": 794541.46, "Math": 210627.58, "History": 406557.9}
FD_CFG = {"fds": [{"id": "dept_to_budget", "determinant": ["dept_name"],
                   "dependent": "budget", "confidence": 1.0}]}


def toy_frame(n=120, seed=0):
    """A table where dept_name -> budget holds exactly, plus a free column."""
    rng = np.random.default_rng(seed)
    depts = list(DEPT_BUDGET)
    # Uneven on purpose: History is rare, so the frequency buckets differ.
    dept = rng.choice(depts, size=n, p=[0.5, 0.45, 0.05])
    # budget deliberately NOT last: a dependent that ends the row is scored
    # against EOS rather than ",", and that path deserves its own test.
    return pd.DataFrame({
        "dept_name": dept,
        "budget": [DEPT_BUDGET[d] for d in dept],
        "credits": rng.integers(3, 5, size=n),
    })


def toy_fdset(df):
    return FDSet.from_config(FD_CFG).fit(df)


# --------------------------------------------------------------------------
# format_cell -- the text a value is written as
# --------------------------------------------------------------------------

@check
def test_format_cell_follows_column_dtype():
    ints = pd.Series([1, 2], dtype="int64")
    floats = pd.Series([2249.0, 1.5], dtype="float64")
    # A whole float stays a float: BRFSS trained on "2249.0" and never on "2249".
    assert M.format_cell(2249.0, floats.dtype) == "2249.0"
    assert M.format_cell(13, ints.dtype) == "13"
    assert M.format_cell(13.0, ints.dtype) == "13"
    assert M.format_cell(None, floats.dtype) == "None"
    assert M.format_cell(float("nan"), floats.dtype) == "None"
    assert M.format_cell(" Physics ", None) == "Physics"


# --------------------------------------------------------------------------
# Wilson interval
# --------------------------------------------------------------------------

@check
def test_wilson_interval_bounds():
    lo, hi = M.wilson_interval(0, 100)
    assert lo == 0.0 and 0.02 < hi < 0.05, (lo, hi)      # zero events is not certainty
    lo, hi = M.wilson_interval(50, 100)
    assert 0.39 < lo < 0.41 and 0.59 < hi < 0.61, (lo, hi)
    lo, hi = M.wilson_interval(3, 20000)
    assert lo < 0.00015 < hi                              # a rate this small is mostly noise
    assert all(np.isnan(v) for v in M.wilson_interval(0, 0))


# --------------------------------------------------------------------------
# Metric 1 -- violation rate
# --------------------------------------------------------------------------

@check
def test_violation_rate_counts_exactly_the_planted_errors():
    train = toy_frame()
    fdset = toy_fdset(train)
    fd = fdset.get("dept_to_budget")

    clean = toy_frame(n=60, seed=1)
    res = M.fd_violation_rate(clean, fdset, fd)
    assert res["n_violations"] == 0, res
    assert res["n_evaluated"] == 60

    # Plant 7 wrong budgets.
    dirty = clean.copy()
    dirty.loc[dirty.index[:7], "budget"] = 123456.78
    res = M.fd_violation_rate(dirty, fdset, fd)
    assert res["n_violations"] == 7, res
    assert abs(res["violation_rate"] - 7 / 60) < 1e-12
    lo, hi = res["violation_rate_ci95"]
    assert lo < 7 / 60 < hi


@check
def test_violation_rate_ignores_int_float_and_whitespace_differences():
    train = toy_frame()
    fdset = toy_fdset(train)
    fd = fdset.get("dept_to_budget")

    df = toy_frame(n=30, seed=2)
    # How generated rows actually come back: numbers as strings, text padded.
    df["budget"] = df["budget"].map(lambda v: f"{v}")
    df["dept_name"] = df["dept_name"].map(lambda s: f" {s} ")
    res = M.fd_violation_rate(df, fdset, fd)
    assert res["n_violations"] == 0, res


@check
def test_unseen_department_is_not_a_violation():
    train = toy_frame()
    fdset = toy_fdset(train)
    fd = fdset.get("dept_to_budget")

    df = toy_frame(n=20, seed=3)
    df.loc[df.index[:5], "dept_name"] = "Hogwarts"       # never in training
    df.loc[df.index[:5], "budget"] = 1.0
    res = M.fd_violation_rate(df, fdset, fd)
    assert res["n_unseen_determinant"] == 5, res
    assert res["n_evaluated"] == 15 and res["n_violations"] == 0, res


# --------------------------------------------------------------------------
# Metric 3 -- by determinant frequency
# --------------------------------------------------------------------------

@check
def test_buckets_split_by_training_frequency():
    train = toy_frame(n=400)
    fdset = toy_fdset(train)
    fd = fdset.get("dept_to_budget")
    support = fdset.support[fd.id]
    # History is the rare one by construction.
    assert support[("History",)] < support[("Physics",)]

    df = toy_frame(n=200, seed=4)
    # Every History row wrong, every other row right.
    hist = df.index[df["dept_name"] == "History"]
    df.loc[hist, "budget"] = 999.0
    out = M.violation_by_determinant_frequency(df, fdset, fd, support,
                                               buckets=[1, 10, 100, 1000])
    rare = M.bucket_label(support[("History",)], [1, 10, 100, 1000])
    common = M.bucket_label(support[("Physics",)], [1, 10, 100, 1000])
    assert out[rare]["violation_rate"] == 1.0, out
    assert out[common]["violation_rate"] == 0.0, out
    assert out[rare]["n"] == len(hist)


# --------------------------------------------------------------------------
# Metric 2 -- IPM, against a stub model with known preferences
# --------------------------------------------------------------------------

class StubLM(torch.nn.Module):
    """Assigns almost all probability to one fixed continuation.

    logits[t] favour preferred[t + 1], so the sequence `preferred` is what the
    model "wants" to write; every other token at that position is uniform
    background. strength has to clear the vocabulary: at 12 the preferred token
    holds only exp(12)/(exp(12)+50256) = 0.76 of the mass, so a five-token
    budget scored 0.26 and the test failed on its own fixture rather than on
    the metric. Beyond preferred's length the output is uniform, which is why a
    candidate that is a token-prefix of a longer one cannot score as correct.
    """

    def __init__(self, preferred_ids, vocab_size, strength=30.0):
        super().__init__()
        self.preferred = list(preferred_ids)
        self.vocab_size = vocab_size
        self.strength = strength

    def forward(self, input_ids=None, attention_mask=None, **kw):
        b, t = input_ids.shape
        logits = torch.zeros(b, t, self.vocab_size)
        for pos in range(min(t, len(self.preferred) - 1)):
            logits[:, pos, self.preferred[pos + 1]] = self.strength
        return type("Out", (), {"logits": logits})()


def ipm_fixture(tokenizer, writes="Math"):
    """One Math context, and a stub that writes `writes`'s budget after it.

    writes="Math" is a model that knows the rule; writes="History" is one that
    confidently breaks it. The FD mapping is never touched: rewriting it would
    also shrink dom(A) (the domain is the set of mapped values), and IPM_renorm
    would then be measuring a two-value domain rather than a wrong model.
    """
    train = toy_frame(n=90, seed=5)
    fdset = toy_fdset(train)
    fd = fdset.get("dept_to_budget")
    contexts = pd.DataFrame([{"dept_name": "Math", "budget": DEPT_BUDGET["Math"],
                              "credits": 3}])
    columns = list(train.columns)
    prompt = M.build_ipm_prompt(contexts.iloc[0], fd, columns, dict(train.dtypes))
    written = f" {M.format_cell(DEPT_BUDGET[writes], train['budget'].dtype)},"
    preferred = (tokenizer(prompt, add_special_tokens=False)["input_ids"]
                 + tokenizer(written, add_special_tokens=False)["input_ids"])
    return train, fdset, fd, contexts, columns, StubLM(preferred, len(tokenizer))


@check
def test_ipm_is_near_zero_when_the_model_prefers_the_correct_value():
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("gpt2")
    train, fdset, fd, contexts, columns, stub = ipm_fixture(tok)

    res = M.invalid_probability_mass(stub, tok, fdset, fd, contexts, columns,
                                     device="cpu", reference=train)
    assert res["n_contexts"] == 1, res
    assert res["IPM_raw"] < 0.01, res["IPM_raw"]
    assert res["example"]["p_correct"] > 0.99, res["example"]
    assert res["example"]["top3"][0][0] == M.format_cell(
        DEPT_BUDGET["Math"], train["budget"].dtype)


@check
def test_ipm_goes_to_one_when_the_model_writes_the_wrong_value():
    """The control the metric never had: it must MOVE when the model is wrong.

    Same context, but the stub now writes History's budget where the rule
    requires Math's. A metric stuck at ~0 -- which the padding bug's mirror
    image would be -- fails here.
    """
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("gpt2")
    train, fdset, fd, contexts, columns, stub = ipm_fixture(tok, writes="History")

    res = M.invalid_probability_mass(stub, tok, fdset, fd, contexts, columns,
                                     device="cpu", reference=train)
    assert res["IPM_raw"] > 0.99, res["IPM_raw"]
    assert res["IPM_renorm"] > 0.99, res["IPM_renorm"]
    # and it must blame the right value
    assert res["example"]["top3"][0][0] == M.format_cell(
        DEPT_BUDGET["History"], train["budget"].dtype), res["example"]["top3"]


@check
def test_scoring_is_unaffected_by_batching_and_padding():
    """Candidates of different token lengths must score the same alone.

    This is the bug that made dept_to_budget report 0.082 in every run: the 3
    budgets that tokenize to 4 pieces were padded and read one position late.
    """
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("gpt2")
    train, fdset, fd, contexts, columns, stub = ipm_fixture(tok)
    prompt_ids = tok(M.build_ipm_prompt(contexts.iloc[0], fd, columns,
                                        dict(train.dtypes)),
                     add_special_tokens=False)["input_ids"]
    cands = [tok(f" {t},", add_special_tokens=False)["input_ids"]
             for t in [" 794541.46", " 210627.58", " 1.0", " 123456789.25"]]
    lengths = {len(c) for c in cands}
    assert len(lengths) > 1, "the point of this test is mixed lengths"

    batched = M.score_candidates(stub, prompt_ids, cands, "cpu", batch_size=8, pad_id=0)
    alone = [M.score_candidates(stub, prompt_ids, [c], "cpu", 1, 0)[0] for c in cands]
    assert np.allclose(batched, alone, atol=1e-4), list(zip(batched, alone))


# --------------------------------------------------------------------------
# Fidelity
# --------------------------------------------------------------------------

@check
def test_marginal_distance_is_zero_for_identical_and_one_for_disjoint():
    df = toy_frame(n=200, seed=6)
    same = M.marginal_distance(df, df.copy())
    assert same["_mean"] < 1e-9, same["_mean"]

    other = df.copy()
    other["dept_name"] = "Astronomy"          # shares nothing with the real column
    d = M.marginal_distance(df, other)
    assert abs(d["dept_name"]["tv_distance"] - 1.0) < 1e-9, d["dept_name"]


@check
def test_correlation_delta_is_zero_for_identical_frames():
    df = toy_frame(n=300, seed=7)
    d = M.correlation_delta(df, df.copy())
    assert d["mean_abs_corr_delta"] < 1e-9, d
    assert d["n_columns_compared"] == 3, d


@check
def test_correlation_delta_moves_when_a_relationship_is_broken():
    df = toy_frame(n=300, seed=8)
    broken = df.copy()
    # Shuffle budget away from its department: the dept/budget association dies.
    broken["budget"] = broken["budget"].sample(frac=1, random_state=0).values
    d = M.correlation_delta(df, broken)
    assert d["mean_abs_corr_delta"] > 0.1, d


# --------------------------------------------------------------------------
# Utility sizing and malformed reporting
# --------------------------------------------------------------------------

@check
def test_utility_sample_matches_sizes_and_resets_the_index():
    df = toy_frame(n=500, seed=9)
    small = utility_sample(df, 100, seed=1234)
    assert len(small) == 100
    assert list(small.index) == list(range(100))         # correlation_ratio needs this
    # Same seed, same rows: two runs must be comparable.
    assert small.equals(utility_sample(df, 100, seed=1234))
    # Fewer rows than asked for: return everything, never upsample.
    assert len(utility_sample(df, 10_000, seed=1234)) == 500


def utility_frames(train_classes, test_classes, n=120, seed=0):
    """(train, test) for a 3-class problem, restricted to the classes given."""
    rng = np.random.default_rng(seed)

    def frame(classes, m):
        lab = rng.choice(classes, size=m)
        # A feature that carries the label, so a working model scores well.
        return pd.DataFrame({
            "x1": [{"a": 0.0, "b": 5.0, "c": 10.0}[c] + rng.normal(0, 0.3) for c in lab],
            "x2": rng.normal(size=m),
            "label": lab,
        })

    return frame(train_classes, n), frame(test_classes, n // 2)


@check
def test_utility_runs_when_a_class_is_missing_from_the_training_rows():
    """The crash the smoke run hit: labels {a, c} encode to {0, 2}, not {0, 1}.

    Synthetic data misses a rare class routinely, and XGBoost rejects a label
    set with a gap ("Invalid classes inferred"). That has to cost utility, not
    abort the metric.
    """
    from DPOUtils import train_and_predict
    train, test = utility_frames(["a", "c"], ["a", "b", "c"])
    _, _, _, m = train_and_predict(train, "label", test_df=test,
                                   return_metrics=True, task="classification")
    # The model can only be fitted as binary, but the TASK has three classes,
    # and the score must be averaged over all three.
    assert m["fit_task"] == "binary" and m["n_classes_train"] == 2, m
    assert m["task"] == "multi_class" and m["n_classes_real"] == 3, m
    # Every test row of the missing class counts as an error, never dropped.
    assert m["n_test_rows_of_unseen_class"] > 0, m
    assert 0.0 <= m["f1"] <= 1.0 and not np.isnan(m["f1"]), m


@check
def test_missing_class_scores_zero_in_the_average_not_left_out():
    """BRFSS dpo_t3_030 generated 2 of 5 classes and scored a 2-class macro F1.

    x1 separates the classes perfectly, so the two trainable classes score
    ~1.0 each. Averaged over all three real classes, the missing one adds a 0:
    the result must be ~2/3, never ~1.
    """
    from DPOUtils import train_and_predict
    train, test = utility_frames(["a", "c"], ["a", "b", "c"], n=300, seed=7)
    _, _, _, m = train_and_predict(train, "label", test_df=test,
                                   return_metrics=True, task="classification")
    assert m["f1_average"] == "macro", m
    assert 0.5 < m["f1"] < 0.72, m


@check
def test_utility_scores_a_clean_three_class_problem():
    from DPOUtils import train_and_predict
    train, test = utility_frames(["a", "b", "c"], ["a", "b", "c"], n=240, seed=3)
    _, _, _, m = train_and_predict(train, "label", test_df=test,
                                   return_metrics=True, task="classification")
    assert m["task"] == "multi_class" and m["n_classes_train"] == 3, m
    assert m["n_test_rows_of_unseen_class"] == 0, m
    # x1 separates the classes, so a working pipeline must score well.
    assert m["f1"] > 0.8 and m["auroc"] > 0.9, m
    assert m["n_train"] == 240


@check
def test_numeric_labels_are_classified_not_regressed():
    """BRFSS's DIABETE4 is 1.0/2.0/3.0: a class label stored as a number."""
    from DPOUtils import train_and_predict
    train, test = utility_frames(["a", "b", "c"], ["a", "b", "c"], n=180, seed=4)
    as_num = {"a": 1.0, "b": 2.0, "c": 3.0}
    train["label"] = train["label"].map(as_num)
    test["label"] = test["label"].map(as_num)
    _, _, _, m = train_and_predict(train, "label", test_df=test,
                                   return_metrics=True, task="classification")
    assert m["task"] == "multi_class" and "f1" in m, m
    # Without task="classification" the same column is inferred as a quantity.
    _, _, _, m2 = train_and_predict(train, "label", test_df=test,
                                    return_metrics=True)
    assert m2["task"] == "regression" and "rmse" in m2, m2


@check
def test_malformed_summary_reports_rate_and_interval():
    stats = {"generated_total": 200, "kept": 160, "malformed_rate": 0.2,
             "missing_by_column": {"grade": 40}, "ended_without_eos": 0}
    out = M.malformed_summary(stats)
    assert out["malformed_rate"] == 0.2
    lo, hi = out["malformed_rate_ci95"]
    assert lo < 0.2 < hi and hi - lo < 0.2, (lo, hi)
    assert out["missing_by_column"] == {"grade": 40}


# --------------------------------------------------------------------------
# Null handling -- a blank cell is a malformed row, not a wrong value
# --------------------------------------------------------------------------

@check
def test_blank_dependent_is_excluded_not_counted_as_a_violation():
    """A row the model left empty must not be charged to the violation rate.

    `deps != expected` is True when deps is None, so before this was fixed a
    blank cell was reported as a wrong value -- double-charging the same row
    against both the malformed rate and the violation rate, and inflating the
    violation rate exactly when DPO starts damaging the generator.
    """
    df = toy_frame(60)
    fdset = toy_fdset(df)
    fd = fdset.get("dept_to_budget")

    gen = df.copy()
    gen.loc[0, "budget"] = np.nan          # blank dependent, determinant intact
    gen.loc[1, "dept_name"] = np.nan       # blank determinant
    gen.loc[2, "budget"] = 999.0           # a genuine wrong value

    mask, info = fdset.violations(gen, fd)
    assert info["n_violations"] == 1, info            # only the planted one
    assert bool(mask.iloc[2]) and not bool(mask.iloc[0])
    assert info["n_null_dependent"] == 1, info
    assert info["n_null_determinant"] == 1, info
    # Both blanks leave the denominator, so they cannot dilute the rate either.
    assert info["n_evaluated"] == len(gen) - 2, info

    # And the count must reach metrics.json, or a reader cannot tell an excluded
    # blank from a row that was never generated.
    rate = M.fd_violation_rate(gen, fdset, fd)
    assert rate["n_null_dependent"] == 1, rate
    assert rate["violation_rate"] == 1 / info["n_evaluated"], rate


@check
def test_null_determinant_and_dependent_stay_out_of_mapping_and_domain():
    """(None,) is not NaN, so dropna() left it in the mapping.

    Its value then joined dom(A) -- an extra candidate the model is scored
    against, and a different IPM_renorm denominator. A key whose modal value
    came out None is worse still: violations() would then score every correct
    row on that key as wrong.
    """
    df = toy_frame(120)
    clean = toy_fdset(df)
    fd = clean.get("dept_to_budget")

    dirty = df.copy()
    dirty.loc[dirty.index[:10], "dept_name"] = np.nan   # null determinants
    dirty.loc[dirty.index[10:20], "budget"] = np.nan    # null dependents
    fitted = toy_fdset(dirty)

    mapping = fitted.mappings[fd.id]
    assert not any(k is None or any(v is None for v in k) for k in mapping), mapping
    assert not any(v is None for v in mapping.values()), mapping
    assert None not in fitted.domain(fd)
    # The nulls removed no real value, so the domain is unchanged.
    assert fitted.domain(fd) == clean.domain(fd)


# --------------------------------------------------------------------------
# Frequency bucketing -- the IPM lookup
# --------------------------------------------------------------------------

@check
def test_bucketed_ipm_matches_support_and_ignores_unmatched_keys():
    """train_support is keyed by tuple, ipm_per_key by str(tuple).

    The lookup joining them used to scan all of train_support per IPM key,
    which is 108,735 x 500 str() calls on BRFSS. This pins the RESULT so the
    dict-indexed version cannot drift: each IPM value must land in the bucket
    its key's training support implies, and a key absent from train_support
    must be skipped rather than mis-bucketed.
    """
    df = toy_frame(200)
    fdset = toy_fdset(df)
    fd = fdset.get("dept_to_budget")

    # Counts set explicitly rather than measured: the point of the test is that
    # each IPM value lands in the bucket its key's support implies, so the three
    # keys must sit in three DIFFERENT buckets. Drawn from the frame they do not
    # (88 and 15 are both 11-100).
    frequent, middling, rare = (("Physics",), ("Math",), ("History",))
    support = {frequent: 5000, middling: 50, rare: 3}
    buckets = (1, 10, 100, 1000)
    b_freq, b_mid, b_rare = (M.bucket_label(support[k], buckets)
                             for k in (frequent, middling, rare))
    assert len({b_freq, b_mid, b_rare}) == 3, (b_freq, b_mid, b_rare)

    ipm_per_key = {
        str(frequent): {"IPM_raw": 0.25},
        str(rare): {"IPM_raw": 0.75},
        "('NotADept',)": {"IPM_raw": 0.99},             # absent from support
    }
    out = M.violation_by_determinant_frequency(
        df, fdset, fd, support, buckets=buckets, ipm_per_key=ipm_per_key)

    assert out[b_freq]["IPM_test_prompts"] == 0.25, out
    assert out[b_rare]["IPM_test_prompts"] == 0.75, out
    # No IPM was supplied for the middling key, so that bucket must carry none
    # rather than borrow a neighbour's.
    assert "IPM_test_prompts" not in out[b_mid], out
    # 0.99 belongs to no bucket, so no bucket may average it in.
    assert all(abs(v.get("IPM_test_prompts", 0) - 0.99) > 1e-9 for v in out.values()), out


# --------------------------------------------------------------------------
# Utility target -- declared, not positional
# --------------------------------------------------------------------------

@check
def test_utility_target_prefers_the_declared_column():
    """The target was taken as train.columns[-1].

    That is correct only because dataset_utils.move_target_last enforces it at
    prep time -- a convention in another file, not a contract. A frame prepared
    without it scored whatever sat last, silently.
    """
    from evaluate_fd import utility_target
    df = toy_frame(20)                                   # last column: credits
    assert utility_target({"target": "budget"}, df) == "budget"
    assert utility_target({}, df) == "credits"           # fallback unchanged
    try:
        utility_target({"target": "no_such_column"}, df)
    except KeyError:
        pass
    else:
        raise AssertionError("a declared target not in the frame must raise")


@check
def test_fd_pair_ends_with_eos_when_the_moved_determinant_leaves_the_dependent_last():
    """Order [credits, budget, dept_name]: dept_name moves up before budget,
    so every other column is stated and budget ends the row -- EOS, not ","."""
    from DPOFeatureAndTarget import make_fd_pair
    import random
    df = toy_frame(n=60, seed=2)
    fs = toy_fdset(df)
    fd = fs.get("dept_to_budget")
    row = df.iloc[0]
    kw = dict(terminator=",", dtypes=df.dtypes.to_dict(), reference=df)
    last = make_fd_pair(row, fd, fs, ["credits", "budget", "dept_name"], random.Random(0), **kw)
    assert last["prompt"].endswith("dept_name is " + row["dept_name"] + ", budget is"), last
    assert last["completion_suffix"] == "", last
    mid = make_fd_pair(row, fd, fs, ["budget", "credits", "dept_name"], random.Random(0), **kw)
    assert mid["completion_suffix"] == ",", mid


def onpolicy_fixture():
    df = toy_frame(n=200, seed=5)
    df["credits"] = df["credits"].astype(float)
    return df, toy_fdset(df)


@check
def test_onpolicy_pair_fixes_the_dependent_written_after_its_determinant():
    from onpolicy_pairs import OnPolicyPairBuilder, parse_fields
    df, fs = onpolicy_fixture()
    text = "credits is 3.0, dept_name is Math, budget is 794541.46"   # Physics' budget
    fields = parse_fields(text, list(df.columns))
    pair = OnPolicyPairBuilder(fs, df).build(fields)
    assert pair["prompt"] == "credits is 3.0, dept_name is Math, budget is", pair
    assert pair["chosen"] == " 210627.58" and pair["rejected"] == " 794541.46", pair
    assert pair["completion_suffix"] == "", pair          # runs to the row end


@check
def test_onpolicy_pair_fixes_the_determinant_written_after_its_dependent():
    from onpolicy_pairs import OnPolicyPairBuilder, parse_fields
    df, fs = onpolicy_fixture()
    text = "budget is 210627.58, dept_name is Physics, credits is 4.0"   # Math's budget
    pair = OnPolicyPairBuilder(fs, df).build(parse_fields(text, list(df.columns)))
    assert pair["prompt"] == "budget is 210627.58, dept_name is", pair
    assert pair["chosen"] == " Math, credits is 4.0", pair
    assert pair["rejected"] == " Physics, credits is 4.0", pair


@check
def test_onpolicy_skips_clean_rows_and_text_it_cannot_rebuild():
    from onpolicy_pairs import OnPolicyPairBuilder, parse_fields
    df, fs = onpolicy_fixture()
    cols = list(df.columns)
    ok = "dept_name is Math, budget is 210627.58, credits is 3.0"
    assert OnPolicyPairBuilder(fs, df).build(parse_fields(ok, cols)) is None
    assert parse_fields("dept_name is Math, budget is210627.58, credits is 3.0", cols) is None
    assert parse_fields(ok + ", credits is 4.0", cols) is None          # repeated column
    assert parse_fields("dept_name is Math, budget is 210627.58", cols) is None


# --------------------------------------------------------------------------

def main():
    failures = []
    for fn in CHECKS:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception as e:  # noqa: BLE001 -- a failing check must not stop the rest
            failures.append((fn.__name__, e))
            print(f"FAIL  {fn.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(CHECKS) - len(failures)}/{len(CHECKS)} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
