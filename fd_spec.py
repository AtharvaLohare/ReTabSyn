"""Functional-dependency declaration layer.

An FD says: the value of `dependent` is determined by the values of
`determinant`. `FDSet` holds a collection of them, derives their value
mappings from a training split, and scores violations on generated data.

Both hand-declared FDs and FDs discovered automatically (e.g. by Desbordante,
which returns only column indices and no mapping) go through the same
`fit()` path, so adding discovery later is a pure addition.
"""

from dataclasses import dataclass, field
from typing import Any, Optional

import pandas as pd
import yaml


def canonicalize(value: Any) -> Any:
    """Normalise a cell so both sides of a comparison agree on its identity.

    Generated values come back from _convert_text_to_tabular_data as strings,
    and _legacy_sample then casts numeric columns to float. So one true value
    can appear as 13, 13.0, "13", " 13" or "13.0". Every comparison in this
    module routes through here; skipping it makes every metric silently wrong.

    Integral floats collapse to int so 13.0 == 13. Non-numeric values fall
    back to the stripped string.
    """
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None

    s = str(value).strip()
    if s == "" or s.lower() in {"nan", "none", "<na>"}:
        return None

    try:
        return int(s)
    except ValueError:
        pass
    try:
        f = float(s)
    except ValueError:
        return s
    # 13.0 and 13 must not be treated as different values.
    return int(f) if f.is_integer() else f


@dataclass(frozen=True)
class FD:
    id: str
    determinant: tuple                    # ("education",) -- tuple supports multi-column
    dependent: str
    weight: float = 1.0
    confidence: float = 1.0               # 1.0 = exact; <1.0 = approximate
    source: str = "manual"                # "manual" | "desbordante"
    mapping: Optional[dict] = field(default=None, compare=False)

    def key(self, row) -> tuple:
        """The canonical determinant key for one row (a Series or dict)."""
        return tuple(canonicalize(row[c]) for c in self.determinant)


class FDSet:
    """A list of FDs plus the mappings and support counts derived from data."""

    def __init__(self, fds):
        self.fds = list(fds)
        self._by_id = {fd.id: fd for fd in self.fds}
        # fd.id -> {key: dependent_value}
        self.mappings = {}
        # fd.id -> {key: n_rows_in_train}
        self.support = {}
        # fd.id -> {key: modal_count / total_count}
        self.key_confidence = {}
        # fd.id -> overall empirical confidence of the FD on the fitted data
        self.empirical_confidence = {}
        self._domain_cache = {}

    def __iter__(self):
        return iter(self.fds)

    def __len__(self):
        return len(self.fds)

    def get(self, fd_id: str) -> FD:
        return self._by_id[fd_id]

    @classmethod
    def from_yaml(cls, path: str) -> "FDSet":
        with open(path) as f:
            cfg = yaml.safe_load(f)
        return cls.from_config(cfg)

    @classmethod
    def from_config(cls, cfg: dict) -> "FDSet":
        fds = []
        for entry in cfg.get("fds", []):
            mapping = entry.get("mapping")
            if mapping is not None:
                # YAML keys are scalars for single-column determinants; the
                # internal representation is always a tuple key.
                mapping = {
                    (canonicalize(k),) if not isinstance(k, tuple) else k: canonicalize(v)
                    for k, v in mapping.items()
                }
            fds.append(FD(
                id=entry["id"],
                determinant=tuple(entry["determinant"]),
                dependent=entry["dependent"],
                weight=float(entry.get("weight", 1.0)),
                confidence=float(entry.get("confidence", 1.0)),
                source=entry.get("source", "manual"),
                mapping=mapping,
            ))
        return cls(fds)

    def fit(self, df: pd.DataFrame) -> "FDSet":  # noqa: C901
        """Derive mapping, support and confidence for every FD from `df`.

        For each determinant key the dependent value is decided by majority
        vote, so an approximate FD (confidence < 1) is handled the same way as
        an exact one.
        """
        self._domain_cache.clear()
        for fd in self.fds:
            missing = [c for c in fd.determinant + (fd.dependent,) if c not in df.columns]
            if missing:
                raise KeyError(f"FD '{fd.id}' references columns not in data: {missing}")

            keys = self._keys(df, fd)
            deps = df[fd.dependent].map(canonicalize)
            grouped = pd.DataFrame({"key": keys, "dep": deps})
            # dropna(subset=["key"]) does NOT remove (None,): a tuple holding
            # None is not itself NaN. Such a key would enter the mapping, and
            # its value would then join dom(A) -- adding a candidate the model
            # is scored against and shifting the IPM_renorm denominator.
            #
            # Null dependents are dropped for the same reason one step later: a
            # key whose modal value came out None would map to None, and
            # violations() would then score every correctly-generated row on
            # that key as a violation.
            grouped = grouped[
                grouped["key"].map(
                    lambda k: k is not None and not any(v is None for v in k)
                )
                & grouped["dep"].notna()
            ]

            mapping, support, key_conf = {}, {}, {}
            modal_total = 0
            for key, block in grouped.groupby("key", sort=False):
                counts = block["dep"].value_counts(dropna=False)
                modal, modal_count = counts.index[0], int(counts.iloc[0])
                mapping[key] = modal
                support[key] = int(len(block))
                key_conf[key] = modal_count / len(block)
                modal_total += modal_count

            # A declared mapping wins over the derived one, but support and
            # confidence are still measured on this data.
            self.mappings[fd.id] = fd.mapping if fd.mapping is not None else mapping
            self.support[fd.id] = support
            self.key_confidence[fd.id] = key_conf
            self.empirical_confidence[fd.id] = (
                modal_total / len(grouped) if len(grouped) else float("nan")
            )
        return self

    def _keys(self, df: pd.DataFrame, fd: FD) -> pd.Series:
        """Canonical determinant key per row, as a Series of tuples."""
        cols = [df[c].map(canonicalize) for c in fd.determinant]
        return pd.Series(list(zip(*cols)), index=df.index)

    def violations(self, df: pd.DataFrame, fd: FD):
        """Score `df` against one fitted FD.

        Returns (mask, info). `mask` is True where the dependent value
        disagrees with the mapping, indexed like `df` and False everywhere the
        row was not evaluated. Rows whose determinant key never appeared in
        training are NOT violations -- they are a separate failure mode, and
        conflating the two makes the results uninterpretable.
        """
        if fd.id not in self.mappings:
            raise RuntimeError(f"FDSet.fit() must be called before scoring '{fd.id}'")
        mapping = self.mappings[fd.id]

        keys = self._keys(df, fd)
        deps = df[fd.dependent].map(canonicalize)

        seen = keys.map(lambda k: k in mapping)
        null_key = keys.map(lambda k: any(v is None for v in k))
        # A row the model left BLANK in the dependent column is a malformed row,
        # not a wrong value. `deps != expected` is True when deps is None, so
        # without this the malformed-rate metric and the violation-rate metric
        # would both charge for the same row -- and the violation rate would
        # climb precisely when DPO starts damaging the generator, which is the
        # case these runs exist to detect. Null determinants were already
        # excluded; this closes the other half.
        null_dep = deps.isna()
        evaluable = seen & ~null_key & ~null_dep

        expected = keys.where(evaluable).map(lambda k: mapping.get(k) if k == k else None)
        mask = evaluable & (deps != expected)

        info = {
            "n_rows": int(len(df)),
            "n_evaluated": int(evaluable.sum()),
            "n_unseen_determinant": int((~seen & ~null_key).sum()),
            "n_null_determinant": int(null_key.sum()),
            "n_null_dependent": int((null_dep & ~null_key).sum()),
            "n_violations": int(mask.sum()),
        }
        return mask.fillna(False), info

    def domain(self, fd: FD) -> list:
        """Every dependent value the FD maps to, deduplicated and sorted.

        This is dom(A) for the invalid-probability-mass metric: the set of
        values the model is allowed to produce.

        Cached: rebuilding a 17,199-value sorted list on every call cost 188ms
        against under 1ms for a small domain, and Type III pair construction
        calls this once per row.
        """
        cached = self._domain_cache.get(fd.id)
        if cached is not None:
            return cached
        # canonicalize() again so numpy scalars from value_counts become plain
        # Python ints -- they otherwise leak into json.dump and crash it.
        vals = {canonicalize(v) for v in self.mappings[fd.id].values()}
        vals.discard(None)
        out = sorted(vals, key=lambda v: (isinstance(v, str), v))
        self._domain_cache[fd.id] = out
        return out

    def sample_order(self, rng, p: float):
        """Topological column ordering. Filled in by Phase 5."""
        raise NotImplementedError("Phase 5")
