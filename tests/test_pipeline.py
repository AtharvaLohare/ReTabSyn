"""Planted-error tests for the row parser, the DPO pair builder and the
sampler's discard accounting. Run: python tests/test_pipeline.py

These three decide what a "malformed" row is, what DPO actually trains on, and
what the malformed rate counts -- and both of this project's worst bugs lived
here: days="F,M,W" parsed back as "F" in every generated row, and Type I/II
pairs that always ended with tot_cred taught the model to stop the row there.
Neither was visible in any metric until someone printed the raw text.

No GPU. The sampler tests drive FDGREaT with a stub generate() that returns
token sequences we wrote ourselves, so the expected statuses are known exactly.
"""

import os
import sys

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import DPOFeatureAndTarget as D  # noqa: E402
from custom_begreat import FDGReaT, convert_text_to_tabular_data  # noqa: E402
from fd_metrics import format_cell  # noqa: E402
from fd_spec import FDSet  # noqa: E402

CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


COLUMNS = ["semester", "dept_name", "budget", "days", "tot_cred"]


# --------------------------------------------------------------------------
# The parser: text -> columns
# --------------------------------------------------------------------------

@check
def test_parser_reads_a_complete_row():
    row = "semester is Fall, dept_name is Physics, budget is 794541.46, days is W, tot_cred is 75"
    df = convert_text_to_tabular_data([row], COLUMNS)
    assert df.iloc[0].to_dict() == {
        "semester": "Fall", "dept_name": "Physics", "budget": "794541.46",
        "days": "W", "tot_cred": "75"}, df.iloc[0].to_dict()


@check
def test_parser_marks_a_missing_column_as_placeholder():
    """This is what the malformed rate counts, and how the tot_cred bug showed:
    67 of 81 discarded rows were missing exactly one column, grade."""
    row = "semester is Fall, dept_name is Physics, budget is 1.0, days is W"
    df = convert_text_to_tabular_data([row], COLUMNS)
    assert df.iloc[0]["tot_cred"] == "placeholder", df.iloc[0].to_dict()
    assert (df.iloc[0] == "placeholder").sum() == 1


@check
def test_parser_keeps_a_comma_inside_a_declared_multi_value_column():
    row = "semester is Fall, dept_name is Physics, budget is 1.0, days is F,M,W, tot_cred is 75"
    kept = convert_text_to_tabular_data([row], COLUMNS, multi_value_columns={"days"})
    assert kept.iloc[0]["days"] == "F,M,W", kept.iloc[0]["days"]
    assert kept.iloc[0]["tot_cred"] == "75"
    # Upstream behaviour without the declaration: the value is truncated, which
    # left university's days column at 0.91 TV distance in every run.
    plain = convert_text_to_tabular_data([row], COLUMNS)
    assert plain.iloc[0]["days"] == "F", plain.iloc[0]["days"]


@check
def test_parser_drops_junk_after_a_multi_value_column_instead_of_absorbing_it():
    """A fragment is re-joined only when it has no leading space; ", GARBAGE"
    has one, so it stays junk and the row is not quietly repaired."""
    row = "semester is Fall, dept_name is Physics, budget is 1.0, days is W, GARBAGE, tot_cred is 75"
    df = convert_text_to_tabular_data([row], COLUMNS, multi_value_columns={"days"})
    assert df.iloc[0]["days"] == "W", df.iloc[0]["days"]
    assert df.iloc[0]["tot_cred"] == "75"


@check
def test_parser_treats_the_literal_None_as_missing_and_keeps_the_first_value():
    row = ("semester is Fall, dept_name is None, budget is 1.0, days is W, "
           "tot_cred is 75, tot_cred is 999")
    df = convert_text_to_tabular_data([row], COLUMNS)
    assert df.iloc[0]["dept_name"] is None
    assert df.iloc[0]["tot_cred"] == "75", "a repeated field must not overwrite the first"


# --------------------------------------------------------------------------
# The DPO pair builder
# --------------------------------------------------------------------------

def pair_frame(n=60, seed=0):
    rng = np.random.default_rng(seed)
    dept = rng.choice(["Physics", "Math"], size=n)
    return pd.DataFrame({
        "dept_name": dept,
        "budget": np.where(dept == "Physics", 794541.46, 210627.58),
        "whole_float": rng.choice([2249.0, 3100.0], size=n),
        "tot_cred": rng.integers(60, 130, size=n),
    })


@check
def test_decimals_and_perturbed_values_follow_the_column():
    df = pair_frame()
    assert D._float_decimals(df["budget"]) == 2
    # A column written as "2249.0" must not get a perturbation like "2317.4".
    assert D._float_decimals(df["whole_float"]) == 0

    assert D._perturbed_text(97.6, 75, df["tot_cred"].dtype, 0) == "98"      # int column
    assert D._perturbed_text(812345.123456, 1.0, df["budget"].dtype, 2) == "812345.12"
    assert D._perturbed_text(2317.4, 2249.0, df["whole_float"].dtype, 0) == "2317.0"
    # NaN falls back to the real value rather than writing "nan" into a pair.
    assert D._perturbed_text(float("nan"), 2249.0, df["whole_float"].dtype, 0) == "2249.0"


@check
def test_span_pair_is_real_row_text_with_only_the_perturbed_cell_changed():
    df = pair_frame()
    dtypes, decimals = df.dtypes.to_dict(), {"budget": 2, "whole_float": 0}
    row = df.iloc[0]
    perturbed = row.copy()
    perturbed["budget"] = 111111.11
    order = ["tot_cred", "dept_name", "budget", "whole_float"]

    p = D._span_pair(row, perturbed, order, ["budget"], dtypes, decimals, ",")
    assert p["prompt"].endswith("budget is"), p["prompt"]
    # The terminator lives in completion_suffix, which the trainer appends in
    # place of the EOS it would otherwise add; chosen/rejected are the cell.
    assert p["chosen"] == f" {format_cell(row['budget'], dtypes['budget'])}", p["chosen"]
    assert p["rejected"] == " 111111.11", p["rejected"]
    assert p["completion_suffix"] == ","
    # prompt + chosen must be the row itself, in that order, as GReaT writes it.
    expected = ", ".join(f"{c} is {format_cell(row[c], dtypes[c])}" for c in order[:3])
    assert p["prompt"] + p["chosen"] == expected, p["prompt"] + p["chosen"]


@check
def test_span_pair_ends_the_row_with_eos_only_when_the_cell_is_last():
    df = pair_frame()
    dtypes, decimals = df.dtypes.to_dict(), {"budget": 2, "whole_float": 0}
    row = df.iloc[0]
    perturbed = row.copy()
    perturbed["tot_cred"] = 999
    order = ["dept_name", "budget", "whole_float", "tot_cred"]

    last = D._span_pair(row, perturbed, order, ["tot_cred"], dtypes, decimals, ",")
    assert last["completion_suffix"] == "", "the row genuinely ends here"

    mid = D._span_pair(row, perturbed, ["tot_cred"] + order[:3], ["tot_cred"],
                       dtypes, decimals, ",")
    # Mid-row the true continuation is ", ", never EOS: training EOS here is
    # what took university from 0.44% to 84.38% malformed rows.
    assert mid["completion_suffix"] == ",", mid


@check
def test_pairs_in_random_order_stop_ending_every_row_on_the_target():
    """The regression guard for the tot_cred bug.

    In table order every Type I/II completion ran to the row's end, so 1,044 of
    1,500 pairs finished "tot_cred is N" + EOS and DPO taught the model to stop
    there. In random order that must become a small share, spread over columns.
    """
    df = pair_frame(n=120, seed=2)
    import contextlib
    import io

    def build(order):
        with contextlib.redirect_stdout(io.StringIO()):
            return D.create_perturbed_dataset(df, "tot_cred", p=1, shuffle=True,
                                              pair_order=order).to_list()

    table = build("table")
    random_ = build("random")

    def ends_row_on(pairs, col):
        return sum(1 for d in pairs
                   if d["completion_suffix"] == ""
                   and (d["prompt"] + d["chosen"]).split(", ")[-1].startswith(f"{col} is"))

    assert ends_row_on(table, "tot_cred") > 0.5 * len(table), "fixture no longer reproduces the bug"
    # A shuffled order leaves the target last about 1/n_columns of the time, so
    # the bar scales with the table: twice chance, against ~100% before. (On
    # university's 19 columns the measured share was 30 of 1,500, i.e. 2%.)
    chance = 1 / df.shape[1]
    assert ends_row_on(random_, "tot_cred") < 2 * chance * len(random_), (
        ends_row_on(random_, "tot_cred"), chance * len(random_))
    # and the rows that do end must not all end on the same column
    enders = {(d["prompt"] + d["chosen"]).split(", ")[-1].split(" is ")[0]
              for d in random_ if d["completion_suffix"] == ""}
    assert len(enders) >= 3, enders
    # Every pair must still differ from its rejected side, or it teaches nothing.
    assert all(d["chosen"] != d["rejected"] for d in random_)


@check
def test_fd_pair_states_the_determinant_before_asking_for_the_dependent():
    df = pair_frame()
    fdset = FDSet.from_config({"fds": [{"id": "dept_to_budget",
                                        "determinant": ["dept_name"],
                                        "dependent": "budget"}]}).fit(df)
    fd = fdset.get("dept_to_budget")
    import random as _r
    # An order that puts the determinant AFTER the dependent: unanswerable
    # unless the builder pulls it into the prompt.
    order = ["tot_cred", "budget", "whole_float", "dept_name"]
    pair = D.make_fd_pair(df.iloc[0], fd, fdset, order, _r.Random(0),
                          terminator=",", dtypes=df.dtypes.to_dict(), reference=df)
    assert "dept_name is" in pair["prompt"], pair["prompt"]
    assert pair["prompt"].endswith("budget is"), pair["prompt"]
    assert pair["chosen"] == f" {format_cell(df.iloc[0]['budget'], df['budget'].dtype)}"
    assert pair["rejected"] != pair["chosen"]
    assert pair["completion_suffix"] == ","


# --------------------------------------------------------------------------
# The sampler's discard accounting, against a stub generate()
# --------------------------------------------------------------------------

def sampler_with_rows(texts, ends_with_eos):
    """An FDGReaT whose generate() returns exactly `texts`, one row each."""
    df = pair_frame(n=40)[["dept_name", "budget", "tot_cred"]]
    model = FDGReaT(llm="gpt2", max_length=64)
    model._update_column_information(df)
    model._update_conditional_information(df, "dept_name")
    tok = model.tokenizer
    eos, filler = tok.eos_token_id, tok(" ")["input_ids"][0]

    ids = []
    for text, ended in zip(texts, ends_with_eos):
        seq = tok(text)["input_ids"] + ([eos] if ended else [])
        ids.append(seq)
    width = max(len(s) for s in ids)
    # Pad with a space, not EOS: padding with EOS would make every row look as
    # though the model had ended it, and ended_without_eos could never fire.
    padded = [s + [eos if e else filler] * (width - len(s))
              for s, e in zip(ids, ends_with_eos)]

    class Stub:
        def __call__(self, *a, **kw):
            raise AssertionError("only generate() should be called")

        def generate(self, input_ids=None, **kw):
            body = torch.tensor(padded)
            # The row text is complete on its own; the prompt is prepended
            # exactly as the real model would continue it.
            return torch.cat([input_ids[:len(padded)], body], dim=1)

        def to(self, *a, **kw):
            return self

        def eval(self):
            return self

    model.model = Stub()
    return model, df


@check
def test_sampler_counts_each_discard_reason_and_the_column_that_was_missing():
    good = "dept_name is Math, budget is 210627.58, tot_cred is 75"
    missing = "dept_name is Math, tot_cred is 75"                 # no budget
    bad_number = "dept_name is Math, budget is abc, tot_cred is 75"
    no_eos = "dept_name is Math, budget is 794541.46, tot_cred is 99"
    model, _ = sampler_with_rows([good, missing, bad_number, no_eos],
                                 ends_with_eos=[True, True, True, False])

    df_gen, stats = model._legacy_sample(n_samples=2, k=4, max_length=80,
                                         device="cpu", return_stats=True,
                                         return_text=True)
    raw = stats.pop("raw_rows")
    status = [r["status"] for r in raw]
    assert status.count("missing_column") == 1, status
    assert status.count("bad_number") == 1, status
    assert sorted(s for s in status if s in ("kept", "surplus")) == ["kept", "kept"], status
    assert stats["missing_by_column"] == {"budget": 1}, stats["missing_by_column"]
    assert stats["ended_without_eos"] == 1, stats["ended_without_eos"]
    assert stats["generated_total"] == 4 and stats["kept"] == 2
    assert abs(stats["malformed_rate"] - 0.5) < 1e-9, stats["malformed_rate"]
    assert len(df_gen) == 2 and list(df_gen.columns) == ["dept_name", "budget", "tot_cred"]


@check
def test_sampler_refuses_to_return_an_empty_frame():
    """Job 37146 sampled 0 rows, computed violation rates of nan and wrote them
    to all_runs.csv as if they were results. It must raise instead."""
    model, _ = sampler_with_rows(["dept_name is Math"] * 2, ends_with_eos=[True, True])
    try:
        model._legacy_sample(n_samples=2, k=2, max_length=60, device="cpu",
                             return_stats=True)
    except RuntimeError as e:
        assert "0 usable rows" in str(e), e
    else:
        raise AssertionError("empty sample did not raise")


# --------------------------------------------------------------------------

def main():
    failures = []
    for fn in CHECKS:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception as e:  # noqa: BLE001
            failures.append(fn.__name__)
            print(f"FAIL  {fn.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(CHECKS) - len(failures)}/{len(CHECKS)} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
