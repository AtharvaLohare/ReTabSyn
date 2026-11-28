"""G1: the code carries no dataset-specific values (protocol §13 G1, CLAUDE.md).

Scans every string literal in ``assoc/`` and every word in ``slurm/ar/`` for a
match against any card's dataset name, column names or target classes. A match
is a failure unless it is in ALLOW below, with a reason.
"""
from __future__ import annotations

import ast
import re

import pytest

from assoc.cards import all_cards
from assoc.paths import REPO

SCAN_PY = sorted((REPO / "assoc").rglob("*.py"))
SCAN_SH = sorted(
    p for p in (REPO / "slurm" / "ar").rglob("*")
    if p.is_file() and p.suffix in {".sh", ".sbatch", ""}
)

# Ordinary words that are also some card's column or class (the bank card, 2026-10-28).
# A literal scan cannot tell these senses apart, so each is allowed where its other sense
# is the one meant -- and nowhere else in the Python code.
_JOB_SCRIPT_WORDS = {
    "job": "SLURM's own word (job script, array job)",
    "default": "the S40 sampling setting, not a column",
    "no": "English prose in the comments",
    "previous": "English prose in the comments",
    "noise": "English prose in the comments (the htru2 card, 2026-11-24)",
}

# (file name, literal) -> reason. Every entry is a deliberate exception.
ALLOW: dict[tuple[str, str], str] = {
    ("b5_checks.py", "job"): "a key of SLURM's job record",
    ("sample.py", "default"): "the S40 sampling setting",
    ("vanilla.py", "default"): "the S40 sampling setting",
    ("calibrate.py", "no"): "TRL's save_strategy=\"no\" (S82)",
    ("vanilla.py", "no"): "the vanilla trainer's --save_strategy no (S82)",
    **{(p.name, word): why for p in SCAN_SH for word, why in _JOB_SCRIPT_WORDS.items()},
    # The obesity card, 2026-11-24: its smoking column is called SMOKE, which is also the
    # project's label for smoke-test numbers (CLAUDE.md), used throughout the code.
    **{(p.name, "SMOKE"): "the SMOKE result label (CLAUDE.md), not obesity's smoking column"
       for p in (*SCAN_PY, *SCAN_SH)},
}


def forbidden_tokens() -> dict[str, str]:
    """Token -> what it is, collected from every card on disk."""
    tokens: dict[str, str] = {}
    for card in all_cards():
        raw = card.raw
        tokens[str(raw["name"])] = f"dataset name in {card.path.name}"
        for col in raw.get("columns") or []:
            tokens[str(col)] = f"column of {raw['name']}"
        if raw.get("positive_class") is not None:
            tokens[str(raw["positive_class"])] = f"target class of {raw['name']}"
        for key, value in (raw.get("target_classes") or {}).items():
            tokens[str(key)] = f"target class of {raw['name']}"
            if value is not None:
                tokens[str(value)] = f"target class of {raw['name']}"
        for key in ((raw.get("expected") or {}).get("class_counts") or {}):
            tokens[str(key)] = f"target class of {raw['name']}"
    return tokens


def test_cards_exist():
    assert all_cards(), "no dataset cards found; the G1 scan would be vacuous"


def test_something_is_scanned():
    assert SCAN_PY, "no assoc/*.py files to scan"


@pytest.mark.parametrize("path", SCAN_PY, ids=lambda p: p.name)
def test_no_dataset_literals_in_python(path):
    tokens = forbidden_tokens()
    tree = ast.parse(path.read_text(), filename=str(path))
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            token = node.value
            if token in tokens and (path.name, token) not in ALLOW:
                hits.append(f"line {node.lineno}: {token!r} ({tokens[token]})")
    assert not hits, (
        f"{path.relative_to(REPO)} contains dataset-specific literals; they belong in the card "
        f"(§13 G1):\n  " + "\n  ".join(hits)
    )


@pytest.mark.parametrize("path", SCAN_SH, ids=lambda p: p.name)
def test_no_dataset_words_in_job_scripts(path):
    tokens = forbidden_tokens()
    text = path.read_text()
    hits = []
    for token, what in tokens.items():
        if not token.strip() or (path.name, token) in ALLOW:
            continue
        if re.search(rf"(?<![\w-]){re.escape(token)}(?![\w-])", text):
            hits.append(f"{token!r} ({what})")
    assert not hits, (
        f"{path.relative_to(REPO)} names dataset-specific values; pass --dataset instead "
        f"(§13 G1):\n  " + "\n  ".join(hits)
    )
