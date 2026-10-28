"""One test per dataset-card field, on small hand-made tables (protocol §13 G2).

Every field in docs/ar/datasets.md §1 is exercised here, so the generic loader
is proven without any dataset-specific knowledge.
"""
from __future__ import annotations

import json

import pandas as pd
import pytest

from assoc.cards import load_card_file
from assoc.data import DataError, clean_frame, pool_and_test, read_source, seed_split
from assoc.prepare_data import prepare
from tests.conftest import base_card, card_from, sha256, write_csv, write_zip


def _clean(tmp_path, card_dict, name="tiny"):
    card = card_from(tmp_path, card_dict, name=name)
    return clean_frame(card, repo=tmp_path)


# -- name ------------------------------------------------------------------
def test_name_drives_the_output_file_names(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric), name="mydata")
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    prepare(card, [0], repo=tmp_path)
    assert (tmp_path / "runs" / "mydata" / "data" / "s0" / "mydata_n2_s0.csv").exists()
    assert (tmp_path / "results" / "mydata" / "data_manifest.json").exists()


# -- role / status ---------------------------------------------------------
def test_draft_card_refuses_to_prepare_without_smoke(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric, status="DRAFT"))
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    with pytest.raises(DataError, match="DRAFT card is for profiling and smoke tests only"):
        prepare(card, [0], repo=tmp_path)


def test_draft_card_with_smoke_writes_under_smoke(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric, status="DRAFT"))
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    out = prepare(card, [0], smoke=True, repo=tmp_path)
    assert (tmp_path / "runs" / "tiny" / "smoke" / "data" / "clean.csv").exists()
    assert not (tmp_path / "results" / "tiny").exists(), "smoke output is never committed"
    assert out["label"] == "SMOKE"


# -- source.files: order, sha256, zip members ------------------------------
def test_source_files_are_read_in_order(tmp_path):
    a = write_csv(tmp_path / "a.csv", ["num_a", "label"], [[1, "yes"]])
    b = write_csv(tmp_path / "b.csv", ["num_a", "label"], [[2, "no"]])
    raw = base_card(a, ["num_a", "label"], ["num_a"])
    raw["source"]["files"] = [
        {"path": str(a), "sha256": sha256(a)},
        {"path": str(b), "sha256": sha256(b)},
    ]
    card = card_from(tmp_path, raw)
    df = read_source(card, repo=tmp_path)
    assert list(df["num_a"]) == [1, 2]


def test_source_sha256_mismatch_stops(tmp_path, tiny):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric)
    raw["source"]["files"][0]["sha256"] = "0" * 64
    with pytest.raises(DataError, match="sha256 mismatch"):
        _clean(tmp_path, raw)


def test_zip_members_are_read_in_order_with_skip_first_line(tmp_path):
    zip_path = write_zip(
        tmp_path / "pair.zip",
        {
            "first.data": "1,yes\n2,no\n",
            "second.test": "GARBAGE HEADER LINE\n3,yes\n",
        },
    )
    raw = base_card(zip_path, ["num_a", "label"], ["num_a"])
    raw["source"]["files"] = [
        {"path": str(zip_path), "sha256": sha256(zip_path), "members": ["first.data", "second.test"]}
    ]
    raw["source"]["reader"] = {"header": "none", "skip_first_line": ["second.test"]}
    card = card_from(tmp_path, raw)
    df = read_source(card, repo=tmp_path)
    assert list(df["num_a"]) == [1, 2, 3]


def test_zip_without_members_stops(tmp_path):
    zip_path = write_zip(tmp_path / "p.zip", {"only.csv": "1,yes\n"})
    raw = base_card(zip_path, ["num_a", "label"], ["num_a"])
    raw["source"]["files"] = [{"path": str(zip_path), "sha256": sha256(zip_path)}]
    raw["source"]["reader"] = {"header": "none"}
    with pytest.raises(DataError, match="must list its 'members'"):
        _clean(tmp_path, raw)


# -- source.reader ---------------------------------------------------------
def test_reader_header_none_uses_the_card_columns(tmp_path):
    csv = write_csv(tmp_path / "h.csv", None, [[1, "yes"], [2, "no"]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["source"]["reader"] = {"header": "none"}
    df, _ = _clean(tmp_path, raw)
    assert list(df.columns) == ["num_a", "label"]
    assert list(df["num_a"]) == [1, 2]


def test_reader_names_overrides_the_file_order(tmp_path):
    # The file is label-first; the card wants the target last.
    csv = write_csv(tmp_path / "n.csv", None, [["yes", 1], ["no", 2]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["source"]["reader"] = {"header": "none", "names": ["label", "num_a"]}
    df, _ = _clean(tmp_path, raw)
    assert list(df.columns) == ["num_a", "label"]      # card order wins (step 5)
    assert list(df["num_a"]) == [1, 2]


def test_reader_skipinitialspace_strips_leading_spaces(tmp_path):
    csv = tmp_path / "s.csv"
    csv.write_text("num_a,label\n1, yes\n2, no\n")
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["source"]["reader"] = {"header": 0, "skipinitialspace": True}
    df, _ = _clean(tmp_path, raw)
    assert sorted(df["label"].unique()) == ["no", "yes"]


# -- source.na_values ------------------------------------------------------
def test_na_values_rows_are_counted_then_dropped(tmp_path):
    csv = write_csv(
        tmp_path / "na.csv", ["num_a", "label"], [[1, "yes"], ["?", "no"], [3, "yes"]]
    )
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["source"]["na_values"] = ["?"]
    df, counts = _clean(tmp_path, raw)
    assert counts["raw_rows"] == 3
    assert counts["rows_with_na"] == 1
    assert counts["clean_rows"] == 2
    assert list(df["num_a"]) == [1, 3]


# -- source.value_fixes ----------------------------------------------------
def test_value_fix_strip_suffix(tmp_path):
    csv = write_csv(tmp_path / "v.csv", ["num_a", "label"], [[1, "yes."], [2, "no."]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["source"]["value_fixes"] = [{"column": "label", "strip_suffix": "."}]
    df, _ = _clean(tmp_path, raw)
    assert sorted(df["label"].unique()) == ["no", "yes"]


def test_value_fix_map(tmp_path):
    csv = write_csv(tmp_path / "m.csv", ["num_a", "label"], [[88, "yes"], [2, "no"]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["source"]["value_fixes"] = [{"column": "num_a", "map": {88: 0}}]
    df, _ = _clean(tmp_path, raw)
    assert sorted(df["num_a"]) == [0, 2]


# -- columns ---------------------------------------------------------------
def test_columns_order_is_applied(tmp_path):
    csv = write_csv(tmp_path / "o.csv", ["label", "num_a", "cat"], [["yes", 1, "x"], ["no", 2, "y"]])
    raw = base_card(csv, ["num_a", "cat", "label"], ["num_a"])
    df, _ = _clean(tmp_path, raw)
    assert list(df.columns) == ["num_a", "cat", "label"]


def test_unexpected_source_column_stops(tmp_path):
    csv = write_csv(tmp_path / "x.csv", ["num_a", "label", "surprise"], [[1, "yes", 9]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    with pytest.raises(DataError, match="unexpected=\\['surprise'\\]"):
        _clean(tmp_path, raw)


def test_source_label_column_is_dropped(tmp_path):
    csv = write_csv(
        tmp_path / "sl.csv", ["num_a", "label", "SOURCE_LABEL"], [[1, "yes", "train"], [2, "no", "test"]]
    )
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    df, counts = _clean(tmp_path, raw)
    assert "SOURCE_LABEL" not in df.columns
    assert counts["clean_rows"] == 2, "the generic split replaces SOURCE_LABEL"


# -- types (S15) and value representation (S17) ----------------------------
def test_whole_number_numeric_columns_become_integers(tmp_path):
    csv = write_csv(
        tmp_path / "t.csv", ["num_a", "num_b", "label"], [[1, 1.5, "yes"], ["?", 2.5, "no"], [3, 3.5, "yes"]]
    )
    raw = base_card(csv, ["num_a", "num_b", "label"], ["num_a", "num_b"])
    raw["source"]["na_values"] = ["?"]
    df, _ = _clean(tmp_path, raw)
    assert str(df["num_a"].dtype) == "int64", "read as float because of NA, stored as int (S17)"
    assert str(df["num_b"].dtype) == "float64"


def test_unparseable_numeric_column_stops(tmp_path):
    csv = write_csv(tmp_path / "bad.csv", ["num_a", "label"], [["abc", "yes"]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    with pytest.raises(DataError, match="do not parse"):
        _clean(tmp_path, raw)


# -- text_codes (S17, §13 G2) ---------------------------------------------
def test_text_codes_become_text(tmp_path):
    csv = write_csv(tmp_path / "tc.csv", ["code", "num_a", "label"], [[2.0, 1, "yes"], [7.0, 2, "no"]])
    raw = base_card(csv, ["code", "num_a", "label"], ["num_a"], text_codes=["code"])
    df, _ = _clean(tmp_path, raw)
    assert sorted(df["code"].unique()) == ["c2", "c7"]
    assert df["code"].dtype == object, "a text code must be categorical for the vanilla code"


def test_text_codes_reject_fractional_values(tmp_path):
    csv = write_csv(tmp_path / "tcf.csv", ["code", "num_a", "label"], [[2.37, 1, "yes"]])
    raw = base_card(csv, ["code", "num_a", "label"], ["num_a"], text_codes=["code"])
    with pytest.raises(DataError, match="not whole numbers"):
        _clean(tmp_path, raw)


# -- target_type / positive_class / target_classes -------------------------
def test_target_classes_merge_rename_and_drop(tmp_path):
    csv = write_csv(
        tmp_path / "tc2.csv", ["num_a", "label"],
        [[1, 1], [2, 3], [3, 4], [4, 2], [5, 7]],
    )
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["target_classes"] = {1: "yes", 3: "no", 4: "no"}     # 2 and 7 are not listed -> dropped
    df, counts = _clean(tmp_path, raw)
    assert counts["rows_dropped_by_target_classes"] == 2
    assert counts["clean_rows"] == 3
    assert counts["class_counts"] == {"no": 2, "yes": 1}


def test_regression_target_reports_no_class_counts(tmp_path, tiny):
    csv, _, _ = tiny
    raw = base_card(csv, ["cat", "num_b", "label", "num_a"], ["num_a", "num_b"],
                    target_type="regression", positive_class=None)
    _, counts = _clean(tmp_path, raw)
    assert "class_counts" not in counts


# -- drop_columns ----------------------------------------------------------
def test_drop_columns_removes_a_column_entirely(tmp_path):
    csv = write_csv(tmp_path / "d.csv", ["num_a", "junk", "label"], [[1, "a", "yes"], [2, "b", "no"]])
    raw = base_card(csv, ["num_a", "junk", "label"], ["num_a"], drop_columns=["junk"])
    df, _ = _clean(tmp_path, raw)
    assert "junk" not in df.columns and list(df.columns) == ["num_a", "label"]


def test_a_dropped_numeric_column_is_not_formatted(tmp_path):
    """A dropped column is still typed in the card (every column is), so the value step
    must skip it; dropping a numeric column used to raise KeyError there."""
    csv = write_csv(tmp_path / "d3.csv", ["num_a", "num_drop", "label"], [[1, 5, "yes"], [2, 6, "no"]])
    raw = base_card(csv, ["num_a", "num_drop", "label"], ["num_a", "num_drop"], drop_columns=["num_drop"])
    df, counts = _clean(tmp_path, raw)
    assert list(df.columns) == ["num_a", "label"] and counts["clean_rows"] == 2


def test_drop_columns_happens_before_the_na_drop(tmp_path):
    csv = write_csv(tmp_path / "d2.csv", ["num_a", "junk", "label"], [[1, "?", "yes"]])
    raw = base_card(csv, ["num_a", "junk", "label"], ["num_a"], drop_columns=["junk"])
    raw["source"]["na_values"] = ["?"]
    _, counts = _clean(tmp_path, raw)
    assert counts["rows_with_na"] == 0 and counts["clean_rows"] == 1


# -- transaction_exclude ---------------------------------------------------
def test_transaction_exclude_shapes_the_transaction_view(tmp_path, tiny):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric, transaction_exclude=["num_b"]))
    assert "num_b" not in card.transaction_columns
    assert card.transaction_columns == ["num_a", "cat", "label"]


# -- split (S04-S06) ------------------------------------------------------
def test_split_uses_the_card_values(tmp_path):
    rows = [[i, "yes" if i % 2 else "no"] for i in range(20)]
    csv = write_csv(tmp_path / "sp.csv", ["num_a", "label"], rows)
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["split"] = {"test_size": 0.25, "random_state": 7, "n_train": 6}
    card = card_from(tmp_path, raw)
    clean, _ = clean_frame(card, repo=tmp_path)
    pool, test = pool_and_test(clean, card)
    assert (len(pool), len(test)) == (15, 5)
    train, mine_idx, val_idx = seed_split(pool, card, 0)
    assert len(train) == 6 and len(mine_idx) == 3 and len(val_idx) == 3
    assert sorted(mine_idx + val_idx) == list(range(6)), "indices point into the n_train file"


def test_split_is_identical_for_every_seed(tmp_path):
    rows = [[i, "yes" if i % 2 else "no"] for i in range(20)]
    csv = write_csv(tmp_path / "sp2.csv", ["num_a", "label"], rows)
    card = card_from(tmp_path, base_card(csv, ["num_a", "label"], ["num_a"]))
    clean, _ = clean_frame(card, repo=tmp_path)
    first = list(pool_and_test(clean, card)[1].index)
    for _ in range(3):
        assert list(pool_and_test(clean, card)[1].index) == first


def test_n_train_larger_than_the_pool_stops(tmp_path):
    csv = write_csv(tmp_path / "sm.csv", ["num_a", "label"], [[1, "yes"], [2, "no"]])
    raw = base_card(csv, ["num_a", "label"], ["num_a"])
    raw["split"] = {"test_size": 0.5, "random_state": 0, "n_train": 99}
    card = card_from(tmp_path, raw)
    clean, _ = clean_frame(card, repo=tmp_path)
    pool, _ = pool_and_test(clean, card)
    with pytest.raises(DataError, match="fewer than n_train"):
        seed_split(pool, card, 0)


# -- expected --------------------------------------------------------------
def test_expected_mismatch_stops(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric, expected={"clean_rows": 999})
    card = card_from(tmp_path, raw)
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    with pytest.raises(DataError, match="expected.clean_rows 999 != actual 6"):
        prepare(card, [0], repo=tmp_path)


def test_expected_unknown_key_stops(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric, expected={"made_up": 1}))
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    with pytest.raises(DataError, match="unknown count"):
        prepare(card, [0], repo=tmp_path)


def test_expected_matching_values_pass(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    raw = base_card(csv, columns, numeric, expected={
        "raw_rows": 6, "rows_with_na": 0, "clean_rows": 6,
        "class_counts": {"yes": 3, "no": 3}, "pool_rows": 3, "test_rows": 3,
    })
    card = card_from(tmp_path, raw)
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    out = prepare(card, [0], repo=tmp_path)
    assert out["counts"]["clean_rows"] == 6


# -- outputs ---------------------------------------------------------------
def test_outputs_and_source_label(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    prepare(card, [0, 1], repo=tmp_path)

    base = tmp_path / "runs" / "tiny" / "data"
    assert (base / "manifest.json").exists() and (base / "DONE").exists()
    train = pd.read_csv(base / "s0" / "tiny_n2_s0.csv")
    assert list(train.columns) == columns + ["SOURCE_LABEL"]      # S08, last column
    assert set(train["SOURCE_LABEL"]) == {"train"}
    mine = json.loads((base / "s0" / "mine_idx.json").read_text())
    val = json.loads((base / "s0" / "val_idx.json").read_text())
    assert sorted(mine + val) == [0, 1]
    # the test file does not depend on the seed
    assert (base / "test.csv").exists() and (base / "s1").exists()


def test_done_folder_is_not_recomputed(tmp_path, tiny, monkeypatch):
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    monkeypatch.setenv("ASSOC_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    prepare(card, [0], repo=tmp_path)
    marker = tmp_path / "runs" / "tiny" / "data" / "marker.txt"
    marker.write_text("x")
    out = prepare(card, [0], repo=tmp_path)
    assert out.get("skipped") is True and marker.exists()
    out = prepare(card, [0], repo=tmp_path, force=True)
    assert not marker.exists() and out.get("skipped") is None
