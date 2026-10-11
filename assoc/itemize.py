"""The transaction view: a row becomes a set of ``column=value`` items.

Protocol §4.1 (S10-S17). Ported from ``reference/ar/assoc_audit.py`` (class
``Itemizer``), restructured but with the same logic, plus two generic rules the
reference script did not need on the reference dataset:

* **S14** a column whose most frequent value covers at least
  ``near_constant_share`` of the training rows is left out of the transaction
  view for that seed, and recorded in the spec;
* **§4.1** a value of a categorical column that parses as a number is written
  with ``%g``, so ``2.0`` and ``2`` give the same item.

Nothing here knows any dataset: the numeric columns, the excluded columns and
the thresholds are arguments (§13 G1, G4).
"""
from __future__ import annotations

import math
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd

NA_SUFFIX = "=NA"


def item_column(item: str) -> str:
    """Every item is ``column=value``, so the column is the text before the first '='."""
    return item.split("=", 1)[0]


def format_number(value: float) -> str:
    """Numbers inside item labels are printed with ``%g`` (protocol §4.1)."""
    return f"{value:g}"


def categorical_value(value: Any) -> str:
    """The text of a categorical value inside an item label.

    Whitespace is stripped; a value that parses as a finite number is written
    with ``%g``, so ``2.0`` and ``2`` give the same item.
    """
    text = str(value).strip()
    try:
        number = float(text)
    except (TypeError, ValueError):
        return text
    if not math.isfinite(number):
        return text
    return format_number(number)


def top_value_share(series: pd.Series) -> float:
    """Share of the most frequent value (S14). ``0.0`` for an empty column."""
    counts = series.value_counts()
    if counts.empty:
        return 0.0
    return float(counts.iloc[0] / counts.sum())


class Itemizer:
    """Rows to items, with bins fitted once on the training rows and then frozen.

    Parameters
    ----------
    numeric_cols:
        The card's numeric columns (S15). Every other column is categorical.
    exclude:
        The card's ``transaction_exclude`` (S10).
    n_bins, point_mass_share, near_constant_share:
        The S11/S14 settings, read from ``configs/ar/rules.yaml``.
    """

    def __init__(
        self,
        numeric_cols: Iterable[str],
        exclude: Iterable[str] = (),
        n_bins: int = 5,
        point_mass_share: float = 0.2,
        near_constant_share: float = 0.99,
    ) -> None:
        self.numeric_cols = list(numeric_cols)
        self.exclude = set(exclude)
        self.n_bins = int(n_bins)
        self.point_mass_share = float(point_mass_share)
        self.near_constant_share = float(near_constant_share)
        self.cols: list[str] = []
        self.spec: dict[str, dict] = {}
        self.near_constant: dict[str, float] = {}

    # -- fitting ------------------------------------------------------------
    def fit(self, df: pd.DataFrame) -> "Itemizer":
        """Fit on the training rows: S14 first, then the numeric bins (§4.1)."""
        kept = [c for c in df.columns if c not in self.exclude]
        self.near_constant = {}
        for col in kept:
            share = top_value_share(df[col])
            if share >= self.near_constant_share:
                self.near_constant[col] = share
        self.cols = [c for c in kept if c not in self.near_constant]

        self.spec = {}
        for col in self.cols:
            if col not in self.numeric_cols:
                continue
            x = df[col].astype(float).to_numpy()
            vals, cnts = np.unique(x, return_counts=True)
            mode, share = vals[cnts.argmax()], cnts.max() / len(x)
            if share >= self.point_mass_share:          # point mass -> its own item
                rest = x[x != mode]
                nb = max(1, self.n_bins - 1)
            else:
                mode, rest, nb = None, x, self.n_bins
            if len(rest) >= nb * 5 and nb > 1:
                inner = np.unique(np.quantile(rest, np.linspace(0, 1, nb + 1))[1:-1])
            else:
                inner = np.array([])
            self.spec[col] = dict(mode=mode, inner=inner, labels=self._labels(col, inner))
        return self

    @staticmethod
    def _labels(col: str, inner: np.ndarray) -> list[str]:
        if len(inner) == 0:
            return [f"{col}=any"]
        labs = [f"{col}=<{format_number(inner[0])}"]
        labs += [
            f"{col}=[{format_number(a)},{format_number(b)})"
            for a, b in zip(inner[:-1], inner[1:])
        ]
        labs += [f"{col}=>={format_number(inner[-1])}"]
        return labs

    # -- application --------------------------------------------------------
    def item_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        """One item label per (row, transaction column)."""
        out: dict[str, np.ndarray] = {}
        for col in self.cols:
            if col in self.spec:
                s = self.spec[col]
                x = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
                k = np.searchsorted(s["inner"], x, side="right")
                lab = np.array(s["labels"], dtype=object)[np.clip(k, 0, len(s["labels"]) - 1)]
                if s["mode"] is not None:
                    lab = np.where(x == s["mode"], f"{col}={format_number(s['mode'])}", lab)
                lab = np.where(np.isnan(x), f"{col}{NA_SUFFIX}", lab)
                out[col] = lab
            else:
                out[col] = (col + "=" + df[col].map(categorical_value)).to_numpy()
        return pd.DataFrame(out, index=df.index)

    def onehot(self, df: pd.DataFrame, vocab: Sequence[str] | None = None) -> pd.DataFrame:
        """Boolean item matrix. With ``vocab``, unseen items are counted and dropped (S13)."""
        items = self.item_frame(df)
        oh = pd.get_dummies(items, prefix="", prefix_sep="").astype(bool)
        oh = oh.T.groupby(level=0).any().T                  # merge duplicate names, if any
        if vocab is not None:
            oov = [c for c in oh.columns if c not in set(vocab)]
            oh = oh.reindex(columns=list(vocab), fill_value=False)
            oh.attrs["oov_items"] = oov
        return oh

    def vocab(self, df: pd.DataFrame) -> list[str]:
        """The item vocabulary of the training rows, in one-hot column order."""
        return list(self.onehot(df).columns)

    # -- serialization (bins.json, protocol §4.6) ---------------------------
    def to_spec(self) -> dict:
        return {
            "numeric_columns": list(self.numeric_cols),
            "transaction_exclude": sorted(self.exclude),
            "near_constant_excluded": {c: round(v, 6) for c, v in self.near_constant.items()},
            "columns": list(self.cols),
            "settings": {
                "n_bins": self.n_bins,
                "point_mass_share": self.point_mass_share,
                "near_constant_share": self.near_constant_share,
            },
            "bins": {
                col: {
                    "mode": None if s["mode"] is None else float(s["mode"]),
                    "inner_edges": [float(v) for v in s["inner"]],
                    "labels": list(s["labels"]),
                }
                for col, s in self.spec.items()
            },
        }

    @classmethod
    def from_spec(cls, spec: dict) -> "Itemizer":
        """Rebuild a frozen itemizer from ``bins.json``."""
        settings = spec.get("settings") or {}
        itz = cls(
            spec["numeric_columns"],
            spec.get("transaction_exclude") or (),
            n_bins=settings.get("n_bins", 5),
            point_mass_share=settings.get("point_mass_share", 0.2),
            near_constant_share=settings.get("near_constant_share", 0.99),
        )
        itz.cols = list(spec["columns"])
        itz.near_constant = dict(spec.get("near_constant_excluded") or {})
        itz.spec = {
            col: dict(
                mode=None if s["mode"] is None else float(s["mode"]),
                inner=np.asarray(s["inner_edges"], dtype=float),
                labels=list(s["labels"]),
            )
            for col, s in (spec.get("bins") or {}).items()
        }
        return itz
