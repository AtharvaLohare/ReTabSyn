"""The two additions of 2026-11-02 (user; status.md §7): a card's split.n_aug, and
C variants with a rule subset (pairs.top_k, C_top20).

Both must leave every existing run exactly as it was: a card without n_aug is
vanilla's dynamic SMOTE count, and phase2.yaml's top_k is null.
"""
from __future__ import annotations

import pandas as pd
import pytest
import yaml

from assoc import plan
from assoc.augment import augmented_frame, n_aug_for
from assoc.cards import DYNAMIC_N_AUG, CardError, load_card
from assoc.config import ConfigError, configs_dir, load_phase2_config
from assoc.rules import Rule, leverage, top_k_rules
from assoc.vanilla import (
    c_model_dir,
    is_c_stage,
    model_dir_for,
    phase2_table_dir,
    pretrain_command,
    samples_dir,
)
from tests.conftest import base_card, card_from


# ---------------------------------------------------------------- split.n_aug
def test_a_card_without_n_aug_keeps_vanillas_dynamic_count(tiny, tmp_path):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    assert card.n_aug == DYNAMIC_N_AUG
    assert n_aug_for(1000, card.n_aug) == 5000          # S33 at N = 1,000
    assert load_card("adult").n_aug == DYNAMIC_N_AUG
    assert load_card("bank").n_aug == DYNAMIC_N_AUG


@pytest.mark.parametrize("value", [0, 500])
def test_n_aug_zero_or_a_count_is_accepted(tiny, tmp_path, value):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    raw["split"] = dict(raw["split"], n_aug=value)
    assert card_from(tmp_path, raw).n_aug == value


@pytest.mark.parametrize("value", [-1, -5, True, 1.5, "0"])
def test_any_other_n_aug_is_refused(tiny, tmp_path, value):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    raw["split"] = dict(raw["split"], n_aug=value)
    with pytest.raises(CardError, match="n_aug"):
        card_from(tmp_path, raw)


def test_n_aug_zero_means_the_training_rows_alone():
    train = pd.DataFrame({"a": [1, 2, 3, 4], "b": ["x", "y", "x", "y"]})
    augmented, synthetic = augmented_frame(train, 0, 0)
    assert len(synthetic) == 0
    pd.testing.assert_frame_equal(augmented, train)


def test_the_card_n_aug_reaches_both_vanilla_commands(tiny, tmp_path):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    raw["split"] = dict(raw["split"], n_aug=0)
    card = card_from(tmp_path, raw)
    cmd = pretrain_command(card, 0, data_path=tmp_path / "x.csv", checkpoint_dir=tmp_path,
                           epochs=1, batch_size=1, n_aug=card.n_aug)
    assert cmd[cmd.index("--N_aug") + 1] == "0"


@pytest.mark.parametrize("base_name", ["adult", "bank"])
def test_the_n6000_card_is_its_base_with_6000_rows_and_no_smote(base_name):
    adult, big = load_card(base_name), load_card(f"{base_name}_n6000")
    assert big.is_confirmed
    assert big.n_train == 6000 and big.n_aug == 0
    a, b = dict(adult.raw), dict(big.raw)
    for key in ("name", "role", "split"):
        a.pop(key), b.pop(key)
    assert a == b                                       # same source, columns, types, counts
    assert {k: v for k, v in big.split.items() if k not in ("n_train", "n_aug")} == \
        {k: v for k, v in adult.split.items() if k != "n_train"}


# ------------------------------------------------------------------ top-k rules
def _rule(name, nA, nAb, nb):
    return Rule((f"x={name}",), f"y={name}", {"nA_train": nA, "nAb_train": nAb, "nb_train": nb})


def test_leverage_is_joint_support_minus_the_product_of_supports():
    assert leverage(_rule("a", 400, 300, 500), 1000) == pytest.approx(0.3 - 0.4 * 0.5)


def test_top_k_keeps_the_largest_leverage_in_the_original_order():
    rules = [_rule("small", 50, 40, 500),      # 0.04 - 0.025 = 0.015
             _rule("big", 400, 300, 500),      # 0.10
             _rule("mid", 200, 150, 500),      # 0.05
             _rule("tie", 200, 150, 500)]      # 0.05, later than "mid"
    kept, record = top_k_rules(rules, 2, n_rows=1000)
    assert [r.rhs for r in kept] == ["y=big", "y=mid"]
    assert record["n_rules"] == 4 and record["n_kept"] == 2
    kept3, _ = top_k_rules(rules, 3, n_rows=1000)
    assert [r.rhs for r in kept3] == ["y=big", "y=mid", "y=tie"]
    everything, _ = top_k_rules(rules, 10, n_rows=1000)
    assert everything == rules


def test_top_k_refuses_an_unknown_rank_or_k_below_one():
    with pytest.raises(ValueError):
        top_k_rules([_rule("a", 1, 1, 1)], 1, n_rows=10, rank="lift")
    with pytest.raises(ValueError):
        top_k_rules([_rule("a", 1, 1, 1)], 0, n_rows=10)


def test_the_protocol_config_rakes_every_target_rule():
    assert load_phase2_config()["pairs"]["top_k"] is None


def test_the_top20_config_differs_from_the_protocol_config_in_top_k_only():
    base = load_phase2_config()
    top = load_phase2_config(configs_dir() / "phase2_top20.yaml")
    assert top["pairs"]["top_k"] == 20 and top["pairs"]["top_k_rank"] == "leverage"
    top["pairs"]["top_k"] = None
    assert top == base


@pytest.mark.parametrize("value", [0, -3, 2.5, True, "20"])
def test_a_bad_top_k_is_refused(tmp_path, value):
    cfg = yaml.safe_load((configs_dir() / "phase2.yaml").read_text())
    cfg["pairs"]["top_k"] = value
    path = tmp_path / "p2.yaml"
    path.write_text(yaml.safe_dump(cfg))
    with pytest.raises(ConfigError, match="top_k"):
        load_phase2_config(path)


# ------------------------------------------------------------------ C variants
def test_c_variants_have_their_own_folders_beside_c(tiny, tmp_path, monkeypatch):
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    assert is_c_stage("C") and is_c_stage("C_top20")
    assert not is_c_stage("B") and not is_c_stage("Cx")
    c = phase2_table_dir(card, 0, "C")
    v = phase2_table_dir(card, 0, "C_top20")
    assert v.parent == c.parent and v != c
    assert c_model_dir(card, 0) == c / "model"
    assert model_dir_for(card, 0, "C_top20") == v / "model"
    assert samples_dir(card, 0, "C", "model") == c / "samples" / "model"
    assert samples_dir(card, 0, "C_top20", "default") == v / "samples" / "default"
    assert plan.job_folder(card, 0, "C") == c
    assert plan.job_folder(card, 0, "C", stage="C_top20") == v


# ------------------------------------------------- an explicit --selection (job 43943)
def test_an_explicit_selection_resolves_against_the_repository(tmp_path, monkeypatch):
    from assoc.calibrate import selected_grid_point
    monkeypatch.chdir(tmp_path)                           # a job's own working directory
    point = selected_grid_point(load_card("adult"),
                                path="results/ar/adult/phase2/tuning_selection.json")
    assert point["selected"]["learning_rate"] == pytest.approx(3e-5)
    assert point["selected"]["epochs"] == 1


def test_a_missing_explicit_selection_is_an_error_not_untuned(tmp_path):
    from assoc.calibrate import CalibrateError, selected_grid_point
    with pytest.raises(CalibrateError, match="no tuning selection"):
        selected_grid_point(load_card("adult"), path=tmp_path / "nope.json")


# ------------------------------------------------- a value no int64 column holds (job 43980)
@pytest.mark.parametrize("value", ["123456789012345678901234567890", "9999999999999999999",
                                   "-9223372036854775809", "1e19"])
def test_a_number_beyond_int64_is_a_parse_failure(value):
    from assoc.sample import parse_text
    _, _, reason = parse_text(f"a is {value}, b is x", ["a", "b"], ["a"])
    assert reason == "numeric_unparsable"


def test_numbers_inside_int64_still_parse_and_build_the_frame(tiny, tmp_path):
    from assoc.sample import parse_text, typed_frame
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    rows = []
    for v in ("42", "9223372036854775807", "-3"):
        text = ", ".join(f"{c} is {v if c == numeric[0] else ('1' if c in numeric else 'yes')}"
                         for c in columns)
        record, _, reason = parse_text(text, columns, numeric)
        assert reason is None, v
        rows.append(record)
    assert typed_frame(rows, card)[numeric[0]].tolist() == [42, 9223372036854775807, -3]
    _, _, reason = parse_text(", ".join(f"{c} is {'1e18' if c in numeric else 'yes'}"
                                        for c in columns), columns, numeric)
    assert reason is None


def test_a_whole_float_at_2_63_is_never_wrapped_into_int64(tiny, tmp_path):
    from assoc.sample import typed_frame
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    rec = {c: ("1" if c in numeric else "yes") for c in columns}
    big = dict(rec, **{numeric[0]: "9223372036854775807"})
    flo = dict(rec, **{numeric[0]: "1e18"})
    col = typed_frame([big, flo], card)[numeric[0]]
    assert col.dtype == "float64" and (col > 0).all()


def test_the_greedy20_config_differs_from_the_protocol_config_in_top_k_only():
    base = load_phase2_config()
    greedy = load_phase2_config(configs_dir() / "phase2_greedy20.yaml")
    assert greedy["pairs"]["top_k"] == 20 and greedy["pairs"]["top_k_rank"] == "greedy"
    greedy["pairs"]["top_k"] = None
    greedy["pairs"]["top_k_rank"] = base["pairs"]["top_k_rank"]
    assert greedy == base


def test_greedy_picks_the_rule_furthest_from_its_target_first():
    import pandas as pd
    from assoc.calibrate import greedy_rules
    rows = ([{"x=a": True, "y=a": i < 25, "x=b": False, "y=b": False} for i in range(50)]
            + [{"x=a": False, "y=a": False, "x=b": True, "y=b": i < 40} for i in range(50)])
    oh = pd.DataFrame(rows)
    off = Rule(("x=a",), "y=a", {"nA_train": 500, "nAb_train": 450, "nb_train": 450, "target": 0.9})
    on = Rule(("x=b",), "y=b", {"nA_train": 500, "nAb_train": 400, "nb_train": 400, "target": 0.8})
    kept, record = greedy_rules([on, off], oh, 1, n_rows=1000)
    assert kept == [off] and record["rank"] == "greedy" and record["kept"][0]["step"] == 1
    kept2, record2 = greedy_rules([on, off], oh, 5, n_rows=1000)
    assert kept2 == [on, off] and record2["n_kept"] == 2
    assert [k["step"] for k in record2["kept"]] == [2, 1]
