"""Run folders, seeding and manifests (CLAUDE.md "Reproducibility", protocol §2.2-§2.4).

Every entry point:
  * seeds Python, NumPy and torch (:func:`seed_all`);
  * writes ``manifest.json`` with the protocol §2.3 fields;
  * writes ``DONE`` last.

A folder with ``DONE`` is never recomputed; a folder without ``DONE`` is deleted
before a retry (:func:`prepare_run_dir`).
"""
from __future__ import annotations

import json
import os
import platform
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Iterable

from .cards import Card, sha256_file
from .paths import REPO, lock_file

DONE = "DONE"
MANIFEST = "manifest.json"

# Versions recorded in every manifest (protocol §2.3).
RECORDED_PACKAGES = ("torch", "transformers", "trl", "be-great", "numpy", "pandas", "scikit-learn")


# --------------------------------------------------------------------- seeding
def seed_all(seed: int) -> dict:
    """Seed Python, NumPy and torch. Returns what was seeded, for the manifest."""
    seed = int(seed)
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    seeded = {"python": seed, "pythonhashseed": seed}

    import numpy as np

    np.random.seed(seed)
    seeded["numpy"] = seed

    try:
        import torch
    except ImportError:  # torch is absent only in a stripped test environment
        seeded["torch"] = None
    else:
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
            seeded["torch_cuda"] = seed
        seeded["torch"] = seed
    return seeded


# ------------------------------------------------------------------ provenance
def git_info() -> dict:
    """Current commit and whether the working tree is dirty."""
    def run(*args: str) -> str | None:
        try:
            out = subprocess.run(
                ["git", *args], cwd=REPO, capture_output=True, text=True, timeout=30
            )
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    commit = run("rev-parse", "HEAD")
    status = run("status", "--porcelain")
    return {
        "commit": commit,
        "dirty": None if status is None else bool(status),
        "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
    }


def package_versions() -> dict:
    """Versions from the installed metadata, so nothing heavy has to be imported."""
    from importlib import metadata

    versions: dict[str, Any] = {"python": sys.version.split()[0], "platform": platform.platform()}
    for name in RECORDED_PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def slurm_info() -> dict:
    """SLURM identifiers and the GPU, when running inside a job."""
    env = os.environ
    gpu = None
    if env.get("CUDA_VISIBLE_DEVICES") or env.get("SLURM_JOB_ID"):
        try:
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                capture_output=True, text=True, timeout=60,
            )
            if out.returncode == 0 and out.stdout.strip():
                gpu = out.stdout.strip().splitlines()[0].strip()
        except (OSError, subprocess.SubprocessError):
            gpu = None
    return {
        "job_id": env.get("SLURM_JOB_ID"),
        "array_task_id": env.get("SLURM_ARRAY_TASK_ID"),
        "node": env.get("SLURMD_NODENAME") or platform.node(),
        "gpu": gpu,
    }


def lock_sha256() -> str | None:
    path = lock_file()
    return sha256_file(path) if path.exists() else None


# ---------------------------------------------------------------- run folders
def is_done(run_dir: str | Path) -> bool:
    return (Path(run_dir) / DONE).exists()


def prepare_run_dir(run_dir: str | Path, *, force: bool = False) -> Path:
    """Make ``run_dir`` ready to be written.

    A finished folder (``DONE``) is left alone unless ``force``; an unfinished
    folder is deleted, so a retry never mixes old and new outputs.
    """
    run_dir = Path(run_dir)
    if run_dir.exists():
        if is_done(run_dir) and not force:
            return run_dir
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def count_rows(path: str | Path) -> int | None:
    """Data rows in a CSV (header excluded); ``None`` for anything else."""
    path = Path(path)
    if path.suffix.lower() != ".csv":
        return None
    with open(path, "rb") as fh:
        lines = sum(1 for _ in fh)
    return max(lines - 1, 0)


class RunRecorder:
    """Collects the protocol §2.3 manifest fields, then writes ``manifest.json`` and ``DONE``."""

    def __init__(
        self,
        run_dir: str | Path,
        *,
        card: Card | None = None,
        config: dict | None = None,
        seeds: dict | None = None,
        force: bool = False,
    ) -> None:
        self.run_dir = prepare_run_dir(run_dir, force=force)
        self.card = card
        self.config = dict(config or {})
        self.seeds = dict(seeds or {})
        self.inputs: dict[str, str] = {}
        self.outputs: list[dict] = []
        self.extra: dict[str, Any] = {}
        self.start = time.time()

    # -- collection ---------------------------------------------------------
    def add_input(self, path: str | Path) -> Path:
        path = Path(path)
        self.inputs[self._rel(path)] = sha256_file(path)
        return path

    def add_output(self, path: str | Path, rows: int | None = None) -> Path:
        path = Path(path)
        self.outputs.append(
            {
                "path": self._rel(path),
                "sha256": sha256_file(path),
                "rows": count_rows(path) if rows is None else rows,
                "bytes": path.stat().st_size,
            }
        )
        return path

    def note(self, key: str, value: Any) -> None:
        """Record anything else the run should carry in its manifest."""
        self.extra[key] = value

    def _rel(self, path: Path) -> str:
        path = path.resolve()
        try:
            return str(path.relative_to(REPO))
        except ValueError:
            return str(path)

    # -- output -------------------------------------------------------------
    def manifest(self) -> dict:
        return {
            "dataset": None if self.card is None else self.card.name,
            "card_sha256": None if self.card is None else self.card.sha256,
            "card_status": None if self.card is None else self.card.status,
            "git": git_info(),
            "command": [sys.executable, *sys.argv],
            "config": self.config,
            "inputs": self.inputs,
            "env_lock_sha256": lock_sha256(),
            "versions": package_versions(),
            "slurm": slurm_info(),
            "seeds": self.seeds,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(self.start)),
            "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "duration_s": round(time.time() - self.start, 3),
            "outputs": self.outputs,
            **self.extra,
        }

    def finish(self) -> Path:
        """Write ``manifest.json``, then ``DONE``. Returns the manifest path."""
        path = self.run_dir / MANIFEST
        write_json(path, self.manifest())
        (self.run_dir / DONE).write_text(
            time.strftime("%Y-%m-%dT%H:%M:%S%z") + "\n"
        )
        return path


def json_safe(value: Any) -> Any:
    """Replace every non-finite float with ``None``.

    ``json.dumps`` writes ``NaN`` and ``Infinity``, which are not JSON and which
    other tools refuse to read. A metric that is undefined (an empty rule set, a
    median over no rows) is written as ``null`` instead.
    """
    import math

    if isinstance(value, float):
        return None if not math.isfinite(value) else value
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    try:
        import numpy as np
    except ImportError:          # pragma: no cover - numpy is always present here
        return value
    if isinstance(value, np.floating):
        return None if not np.isfinite(value) else float(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def write_json(path: str | Path, payload: Any) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(json_safe(payload), indent=2, allow_nan=False, default=str) + "\n"
    )
    return path


def sha256_of_each(paths: Iterable[str | Path]) -> dict:
    return {str(p): sha256_file(p) for p in paths}
