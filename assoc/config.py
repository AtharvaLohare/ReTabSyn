"""Reading ``configs/ar/*.yaml`` (protocol §2.1).

``rules.yaml`` carries protocol S11-S29 and S51. Unknown keys are an error: a
setting the code does not know would silently do nothing.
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


class ConfigError(ValueError):
    """A config file does not match the schema."""


def configs_dir() -> Path:
    return REPO / "configs" / "ar"


def rules_path() -> Path:
    return configs_dir() / "rules.yaml"


def load_rules_config(path: str | Path | None = None) -> dict:
    """Load and validate the rule settings."""
    path = Path(path) if path is not None else rules_path()
    if not path.exists():
        raise ConfigError(f"no rule settings at {path}")
    cfg = yaml.safe_load(path.read_text()) or {}
    if not isinstance(cfg, dict):
        raise ConfigError(f"{path}: expected a mapping")
    unknown_sections = sorted(set(cfg) - set(RULES_SCHEMA))
    if unknown_sections:
        raise ConfigError(f"{path}: unknown section(s) {unknown_sections}")
    missing = sorted(set(RULES_SCHEMA) - set(cfg))
    if missing:
        raise ConfigError(f"{path}: missing section(s) {missing}")
    for section, allowed in RULES_SCHEMA.items():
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
