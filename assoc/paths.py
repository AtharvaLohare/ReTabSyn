"""Repository paths. Every path used by the package is derived here.

``REPO`` is resolved from this file's location, so the package works from any
working directory. ``RUNS`` may be overridden with ``ASSOC_RUNS`` (the SLURM
jobs run with their own run folder as the working directory, see
``slurm/ar/common.sh``).
"""
from __future__ import annotations

import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def runs_root() -> Path:
    """Root of the git-ignored run tree (protocol §2.2)."""
    return Path(os.environ.get("ASSOC_RUNS", REPO / "runs")).resolve()


def results_root() -> Path:
    """Root of the committed small outputs (protocol §2.1)."""
    return Path(os.environ.get("ASSOC_RESULTS", REPO / "results" / "ar")).resolve()


def cards_dir() -> Path:
    return REPO / "configs" / "ar" / "datasets"


def lock_file() -> Path:
    return REPO / "env" / "requirements.lock.txt"


def phase2_results_dir(card, *, smoke: bool = False):
    """Where Phase-2's committed tables go -- or the smoke tree, for a smoke run.

    A smoke run is never a result (CLAUDE.md), so it must not write into
    ``results/ar/<d>/``; its outputs live beside the rest of the smoke, under
    ``runs/<d>/smoke/results/``.
    """
    if smoke:
        return runs_root() / card.name / "smoke" / "results"
    return results_root() / card.name / "phase2"
