"""Shared fixtures: tiny hand-made datasets and the cards that describe them."""
from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assoc.cards import load_card_file  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path: Path, header: list[str] | None, rows: list[list]) -> Path:
    lines = []
    if header is not None:
        lines.append(",".join(header))
    for row in rows:
        lines.append(",".join("" if v is None else str(v) for v in row))
    path.write_text("\n".join(lines) + "\n")
    return path


def write_zip(path: Path, members: dict[str, str]) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        for name, text in members.items():
            zf.writestr(name, text)
    return path


def base_card(csv_path: Path, columns: list[str], numeric: list[str], **overrides) -> dict:
    """A minimal valid card for a header-ed CSV, before any override."""
    card = {
        "name": "tiny",
        "role": "pipeline-check",
        "status": "CONFIRMED",
        "source": {
            "files": [{"path": str(csv_path), "sha256": sha256(csv_path)}],
            "reader": {"header": 0},
        },
        "columns": list(columns),
        "types": {
            "numeric": list(numeric),
            "categorical": [c for c in columns if c not in numeric],
        },
        "target_type": "binary",
        "positive_class": "yes",
        "split": {"test_size": 0.5, "random_state": 0, "n_train": 2},
    }
    for key, value in overrides.items():
        card[key] = value
    return card


def card_from(tmp_path: Path, card: dict, name: str = "tiny"):
    """Write ``card`` to YAML and load it through the real validator."""
    card = dict(card)
    card["name"] = name
    path = tmp_path / f"{name}.yaml"
    path.write_text(yaml.safe_dump(card, sort_keys=False))
    return load_card_file(path)


@pytest.fixture
def tiny(tmp_path):
    """A 6-row dataset: two numeric columns, one categorical, a binary target."""
    csv = write_csv(
        tmp_path / "tiny.csv",
        ["num_a", "num_b", "cat", "label"],
        [
            [1, 1.5, "x", "yes"],
            [2, 2.5, "y", "no"],
            [3, 3.5, "x", "yes"],
            [4, 4.5, "y", "no"],
            [5, 5.5, "x", "yes"],
            [6, 6.5, "y", "no"],
        ],
    )
    return csv, ["num_a", "num_b", "cat", "label"], ["num_a", "num_b"]
