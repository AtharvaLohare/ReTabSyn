"""Reading ``configs/ar/*.yaml`` (protocol §2.1).

``rules.yaml`` carries protocol S11-S29 and S51; ``phase2.yaml`` carries
S70-S77 and §10.1-§10.7. Unknown keys are an error: a setting the code does not
know would silently do nothing.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .paths import REPO

RULES_SCHEMA = {
    "itemizer": {"n_bins", "point_mass_share", "near_constant_share"},
    "mining": {
        "min_support", "max_lhs", "min_conf", "min_lift", "min_improvement", "explore_alpha",
    },
    "validation": {"alpha", "method"},
    "groups": {"hard_threshold", "max_jaccard", "frac_target"},
    "forbidden": {"min_expected", "alpha"},
    "gate1": {"min_rules", "target_range"},
    "metrics": {"soft_max", "high_min", "hardening_threshold"},
    "rake": {"iters", "tol"},
}

PHASE2_SCHEMA = {
    "pool": {"rows", "stage", "setting"},
    "baselines": {"rows"},
    "lever_check": {
        "fix_high", "fix_low", "min_stratum_rows", "min_fixed_share", "escalate_gap_share",
    },
    "pairs": {
        "mode", "beta", "lam_cap",
        "n_pairs", "min_abs_log_weight_diff",                  # joint mode
        "combine", "min_abs_lambda", "max_pairs_per_item",     # single mode
        "top_k", "top_k_rank",                                 # C's rule subset (C_top20)
    },
    "noise_gate": {"enabled", "z"},
    "loss": {"beta", "lambda_reg"},
    "tuning": {"seed", "sample_rows", "utility_guard", "max_sample_factor", "grid"},
}
GRID_KEYS = {"learning_rate", "epochs", "batch_size"}
# How C builds its pairs (S71). "joint": whole rows of B's pool, preferred by
# their raking weight (status.md §2.19-§2.24). "single": one consequent value at
# a real row's context, the original C of §2.18, kept to reproduce its runs.
PAIR_MODES = ("joint", "single")
# How C ranks the target rules when pairs.top_k keeps only the first k (user,
# 2026-11-02): leverage = supp(A u b) - supp(A) supp(b) on the training rows.
# "greedy" (user, 2026-11-05): each step adds the rule furthest from its target
# under the current raking weights on B's pool, then re-rakes (status.md §2.37).
TOP_K_RANKS = ("leverage", "greedy")


class ConfigError(ValueError):
    """A config file does not match the schema."""


def configs_dir() -> Path:
    return REPO / "configs" / "ar"


def rules_path() -> Path:
    return configs_dir() / "rules.yaml"


def phase2_path() -> Path:
    return configs_dir() / "phase2.yaml"


def _load_checked(path: Path, schema: dict, what: str) -> dict:
    """Load a YAML config and check it against ``schema`` exactly."""
    if not path.exists() and not path.is_absolute() and (REPO / path).exists():
        # Jobs run in their own working directory (slurm/ar/common.sh), so a
        # path given relative to the repository is resolved against it.
        path = REPO / path
    if not path.exists():
        raise ConfigError(f"no {what} at {path}")
    cfg = yaml.safe_load(path.read_text()) or {}
    if not isinstance(cfg, dict):
        raise ConfigError(f"{path}: expected a mapping")
    unknown_sections = sorted(set(cfg) - set(schema))
    if unknown_sections:
        raise ConfigError(f"{path}: unknown section(s) {unknown_sections}")
    missing = sorted(set(schema) - set(cfg))
    if missing:
        raise ConfigError(f"{path}: missing section(s) {missing}")
    for section, allowed in schema.items():
        got = cfg[section]
        if not isinstance(got, dict):
            raise ConfigError(f"{path}: section {section!r} must be a mapping")
        unknown = sorted(set(got) - allowed)
        if unknown:
            raise ConfigError(f"{path}: unknown key(s) {unknown} in section {section!r}")
        absent = sorted(allowed - set(got))
        if absent:
            raise ConfigError(f"{path}: section {section!r} is missing {absent}")
    return cfg


def load_rules_config(path: str | Path | None = None) -> dict:
    """Load and validate the rule settings (protocol S11-S29, S51)."""
    path = Path(path) if path is not None else rules_path()
    return _load_checked(path, RULES_SCHEMA, "rule settings")


def load_phase2_config(path: str | Path | None = None) -> dict:
    """Load and validate the Phase-2 settings (protocol §10, S70-S77)."""
    path = Path(path) if path is not None else phase2_path()
    cfg = _load_checked(path, PHASE2_SCHEMA, "Phase-2 settings")
    grid = cfg["tuning"]["grid"]
    if not isinstance(grid, dict):
        raise ConfigError(f"{path}: tuning.grid must be a mapping")
    unknown = sorted(set(grid) - GRID_KEYS)
    if unknown:
        raise ConfigError(f"{path}: unknown key(s) {unknown} in tuning.grid")
    absent = sorted(GRID_KEYS - set(grid))
    if absent:
        raise ConfigError(f"{path}: tuning.grid is missing {absent}")
    for key in sorted(GRID_KEYS):
        values = grid[key]
        if not isinstance(values, list) or not values:
            raise ConfigError(f"{path}: tuning.grid.{key} must be a non-empty list")
    top_k = cfg["pairs"]["top_k"]
    if top_k is not None and (not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1):
        raise ConfigError(f"{path}: pairs.top_k must be null (every target rule) or a positive integer")
    if cfg["pairs"]["top_k_rank"] not in TOP_K_RANKS:
        raise ConfigError(
            f"{path}: pairs.top_k_rank is {cfg['pairs']['top_k_rank']!r}; expected one of {TOP_K_RANKS}"
        )
    if cfg["pairs"]["mode"] not in PAIR_MODES:
        raise ConfigError(
            f"{path}: pairs.mode is {cfg['pairs']['mode']!r}; expected one of {PAIR_MODES}"
        )
    return cfg
