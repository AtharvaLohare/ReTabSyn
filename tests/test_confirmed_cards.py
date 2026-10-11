"""Every CONFIRMED card must have its committed data manifest, rules and Gate 1 record.

protocol §13 G9/G10 and roadmap B2: a dataset is run only after its card is
CONFIRMED and committed, and its Gate 1 result is recorded whether it passes or
fails. These tests check the bookkeeping, not the verdict.
"""
from __future__ import annotations

import json

import pytest

from assoc.cards import all_cards, load_card
from assoc.config import load_rules_config
from assoc.paths import results_root

CONFIRMED = [c.name for c in all_cards() if c.raw.get("status") == "CONFIRMED"]
SEEDS = (0, 1, 2)
RULE_FILES = ("bins.json", "rules.json", "forbidden.json", "summary.json")


def test_at_least_one_card_is_confirmed():
    assert CONFIRMED


@pytest.mark.parametrize("dataset", CONFIRMED)
def test_card_loads_and_is_confirmed(dataset):
    card = load_card(dataset)
    assert card.is_confirmed
    assert card.target in card.columns
    assert set(card.transaction_exclude) <= set(card.columns)


@pytest.mark.parametrize("dataset", CONFIRMED)
def test_committed_data_manifest(dataset):
    path = results_root() / dataset / "data_manifest.json"
    assert path.exists(), f"missing {path}; run `python -m assoc.prepare_data --dataset {dataset}`"
    payload = json.loads(path.read_text())
    card = load_card(dataset)
    assert payload["card_sha256"] == card.sha256, (
        f"{path} was written for another version of the card; re-run data preparation"
    )
    assert payload["card_status"] == "CONFIRMED"


@pytest.mark.parametrize("dataset", CONFIRMED)
def test_committed_rules_and_gate1_record(dataset):
    cfg = load_rules_config()
    card = load_card(dataset)
    for seed in SEEDS:
        directory = results_root() / dataset / "rules" / f"s{seed}"
        for name in RULE_FILES:
            assert (directory / name).exists(), f"missing {directory / name}"
        summary = json.loads((directory / "summary.json").read_text())
        assert summary["card_sha256"] == card.sha256, (
            f"{directory} was mined from another version of the card; re-run the miner"
        )
        gate = summary["gate1"]
        assert gate["min_rules"] == cfg["gate1"]["min_rules"]
        assert gate["target_range"] == list(cfg["gate1"]["target_range"])
        assert isinstance(gate["passes"], bool)
        assert gate["count"] >= 0
