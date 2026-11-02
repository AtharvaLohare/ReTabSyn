"""Dataset cards: the only source of dataset-specific values (protocol S09, §13 G1).

A card is ``configs/ar/datasets/<name>.yaml``. The fields are exactly the ones
in ``docs/ar/datasets.md`` §1 -- an unknown field is an error, because a dataset
that needs a new field changes the protocol (CLAUDE.md: stop and ask).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .paths import cards_dir

# Exactly the fields of docs/ar/datasets.md §1.
CARD_FIELDS = {
    "name", "role", "status", "source", "columns", "types", "target_type",
    "positive_class", "target_classes", "drop_columns", "transaction_exclude",
    "text_codes", "split", "expected",
}
REQUIRED_FIELDS = {
    "name", "role", "status", "source", "columns", "types", "target_type", "split",
}
SOURCE_FIELDS = {"files", "reader", "na_values", "value_fixes"}
FILE_FIELDS = {"path", "sha256", "members"}
READER_FIELDS = {"header", "skipinitialspace", "skip_first_line", "names", "sep"}
FIX_FIELDS = {"column", "strip_suffix", "map"}
SPLIT_FIELDS = {"test_size", "random_state", "n_train", "n_aug"}
SPLIT_REQUIRED = {"test_size", "random_state", "n_train"}
# split.n_aug: the SMOTE rows vanilla adds (its --N_aug). Absent: vanilla's own
# dynamic count (S33). 0: no SMOTE at all (user, 2026-11-02; status.md §7).
DYNAMIC_N_AUG = -114514

ROLES = {"reference", "study", "pipeline-check"}
STATUSES = {"DRAFT", "CONFIRMED"}
TARGET_TYPES = {"binary", "multiclass", "regression"}


class CardError(ValueError):
    """A card is malformed, or asks for something the protocol does not define."""


def _check_keys(got, allowed, required, where: str) -> None:
    if not isinstance(got, dict):
        raise CardError(f"{where}: expected a mapping, got {type(got).__name__}")
    unknown = set(got) - set(allowed)
    if unknown:
        raise CardError(
            f"{where}: unknown field(s) {sorted(unknown)}. The code supports exactly "
            f"the card fields in docs/ar/datasets.md §1; a new field is a stop-and-ask."
        )
    missing = set(required) - set(got)
    if missing:
        raise CardError(f"{where}: missing required field(s) {sorted(missing)}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass(frozen=True)
class Card:
    """A validated dataset card."""

    raw: dict
    path: Path
    sha256: str

    # -- identity -----------------------------------------------------------
    @property
    def name(self) -> str:
        return self.raw["name"]

    @property
    def role(self) -> str:
        return self.raw["role"]

    @property
    def status(self) -> str:
        return self.raw["status"]

    @property
    def is_confirmed(self) -> bool:
        return self.status == "CONFIRMED"

    # -- columns ------------------------------------------------------------
    @property
    def columns(self) -> list[str]:
        """Card order without ``drop_columns``: the columns every table has."""
        dropped = set(self.drop_columns)
        return [c for c in self.raw["columns"] if c not in dropped]

    @property
    def source_columns(self) -> list[str]:
        """Every column the card declares, dropped ones included: the source's columns."""
        return list(self.raw["columns"])

    @property
    def start_column(self) -> str:
        """First column of the card order (S41)."""
        return self.columns[0]

    @property
    def target(self) -> str:
        """Last column of the card order."""
        return self.columns[-1]

    @property
    def numeric(self) -> list[str]:
        dropped = set(self.drop_columns)
        return [c for c in self.raw["types"].get("numeric") or [] if c not in dropped]

    @property
    def categorical(self) -> list[str]:
        dropped = set(self.drop_columns)
        return [c for c in self.raw["types"].get("categorical") or [] if c not in dropped]

    @property
    def drop_columns(self) -> list[str]:
        return list(self.raw.get("drop_columns") or [])

    @property
    def transaction_exclude(self) -> list[str]:
        return list(self.raw.get("transaction_exclude") or [])

    @property
    def text_codes(self) -> list[str]:
        return list(self.raw.get("text_codes") or [])

    @property
    def transaction_columns(self) -> list[str]:
        """Card order minus transaction_exclude (S10). S14 removes more, per seed."""
        excluded = set(self.transaction_exclude)
        return [c for c in self.columns if c not in excluded]

    # -- target -------------------------------------------------------------
    @property
    def target_type(self) -> str:
        return self.raw["target_type"]

    @property
    def positive_class(self) -> Any:
        return self.raw.get("positive_class")

    @property
    def target_classes(self) -> dict | None:
        return self.raw.get("target_classes")

    @property
    def class_order(self) -> list[Any] | None:
        """Class order for a multiclass target (protocol §7.3).

        It is the order in which the distinct kept values appear in
        ``target_classes``. A multiclass card therefore has to spell that map
        out, even when it renames nothing.
        """
        if self.target_type != "multiclass":
            return None
        mapping = self.target_classes
        if not mapping:
            return None
        order: list[Any] = []
        for new in mapping.values():
            if new is not None and new not in order:
                order.append(new)
        return order

    # -- source -------------------------------------------------------------
    @property
    def source(self) -> dict:
        return self.raw["source"]

    @property
    def source_files(self) -> list[dict]:
        return list(self.source["files"])

    @property
    def reader(self) -> dict:
        return dict(self.source.get("reader") or {})

    @property
    def na_values(self) -> list:
        return list(self.source.get("na_values") or [])

    @property
    def value_fixes(self) -> list[dict]:
        return list(self.source.get("value_fixes") or [])

    # -- split and expectations --------------------------------------------
    @property
    def split(self) -> dict:
        return dict(self.raw["split"])

    @property
    def test_size(self) -> float:
        return self.split["test_size"]

    @property
    def random_state(self) -> int:
        return self.split["random_state"]

    @property
    def n_train(self) -> int:
        return self.split["n_train"]

    @property
    def n_aug(self) -> int:
        """The ``--N_aug`` vanilla is given (S33); absent means its dynamic count."""
        return int(self.split.get("n_aug", DYNAMIC_N_AUG))

    @property
    def expected(self) -> dict:
        return dict(self.raw.get("expected") or {})


def validate(raw: dict, where: str = "card") -> None:
    """Raise ``CardError`` unless ``raw`` is a well-formed card."""
    _check_keys(raw, CARD_FIELDS, REQUIRED_FIELDS, where)

    if not isinstance(raw["name"], str) or not raw["name"]:
        raise CardError(f"{where}: 'name' must be a non-empty string")
    if raw["role"] not in ROLES:
        raise CardError(f"{where}: 'role' must be one of {sorted(ROLES)}, got {raw['role']!r}")
    if raw["status"] not in STATUSES:
        raise CardError(f"{where}: 'status' must be one of {sorted(STATUSES)}, got {raw['status']!r}")

    cols = raw["columns"]
    if not isinstance(cols, list) or len(cols) < 2:
        raise CardError(f"{where}: 'columns' must list at least two columns (features and a target)")
    if len(set(cols)) != len(cols):
        raise CardError(f"{where}: 'columns' has duplicates")

    # types partition the columns exactly (S15, §13 G3)
    _check_keys(raw["types"], {"numeric", "categorical"}, set(), f"{where}.types")
    numeric = list(raw["types"].get("numeric") or [])
    categorical = list(raw["types"].get("categorical") or [])
    typed = numeric + categorical
    if sorted(typed) != sorted(cols):
        missing = sorted(set(cols) - set(typed))
        extra = sorted(set(typed) - set(cols))
        dupes = sorted({c for c in typed if typed.count(c) > 1})
        raise CardError(
            f"{where}.types must list every column exactly once as numeric or categorical "
            f"(S15); untyped={missing}, unknown={extra}, listed twice={dupes}"
        )

    # subsets of columns
    for field in ("drop_columns", "transaction_exclude", "text_codes"):
        value = raw.get(field) or []
        if not isinstance(value, list):
            raise CardError(f"{where}.{field}: expected a list")
        unknown = sorted(set(value) - set(cols))
        if unknown:
            raise CardError(f"{where}.{field}: not columns of this card: {unknown}")
    if raw["columns"][-1] in (raw.get("drop_columns") or []):
        raise CardError(f"{where}.drop_columns: the target column cannot be dropped")
    bad_codes = sorted(set(raw.get("text_codes") or []) & set(numeric))
    if bad_codes:
        raise CardError(
            f"{where}.text_codes: {bad_codes} are typed numeric; text codes apply to "
            f"categorical columns stored as numbers (S17, §13 G2)"
        )

    # target
    ttype = raw["target_type"]
    if ttype not in TARGET_TYPES:
        raise CardError(f"{where}: 'target_type' must be one of {sorted(TARGET_TYPES)}, got {ttype!r}")
    if ttype == "binary" and raw.get("positive_class") is None:
        raise CardError(f"{where}: a binary target needs 'positive_class' (protocol §7.3)")
    if ttype == "regression":
        if raw["columns"][-1] not in numeric:
            raise CardError(f"{where}: a regression target must be typed numeric")
        if raw.get("target_classes"):
            raise CardError(f"{where}: 'target_classes' does not apply to a regression target")
    tclasses = raw.get("target_classes")
    if tclasses is not None and not isinstance(tclasses, dict):
        raise CardError(f"{where}.target_classes: expected a mapping {{old: new}} (new null drops the class)")

    # source
    _check_keys(raw["source"], SOURCE_FIELDS, {"files"}, f"{where}.source")
    files = raw["source"]["files"]
    if not isinstance(files, list) or not files:
        raise CardError(f"{where}.source.files: expected a non-empty list, in reading order")
    for i, entry in enumerate(files):
        _check_keys(entry, FILE_FIELDS, {"path", "sha256"}, f"{where}.source.files[{i}]")
    _check_keys(raw["source"].get("reader") or {}, READER_FIELDS, set(), f"{where}.source.reader")
    header = (raw["source"].get("reader") or {}).get("header", "none")
    if header not in ("none", 0, None, "0"):
        raise CardError(f"{where}.source.reader.header: expected 'none' or 0, got {header!r}")
    for i, fix in enumerate(raw["source"].get("value_fixes") or []):
        _check_keys(fix, FIX_FIELDS, {"column"}, f"{where}.source.value_fixes[{i}]")
        if fix["column"] not in cols:
            raise CardError(f"{where}.source.value_fixes[{i}]: {fix['column']!r} is not a column")
        if ("strip_suffix" in fix) == ("map" in fix):
            raise CardError(
                f"{where}.source.value_fixes[{i}]: give exactly one of 'strip_suffix' or 'map'"
            )

    # split
    _check_keys(raw["split"], SPLIT_FIELDS, SPLIT_REQUIRED, f"{where}.split")
    n_aug = raw["split"].get("n_aug", DYNAMIC_N_AUG)
    if not isinstance(n_aug, int) or isinstance(n_aug, bool) or (n_aug < 0 and n_aug != DYNAMIC_N_AUG):
        raise CardError(
            f"{where}.split.n_aug: expected 0 (no SMOTE), a positive row count, or absent "
            f"(vanilla's dynamic count), got {n_aug!r}"
        )
    if not 0 < raw["split"]["test_size"] < 1:
        raise CardError(f"{where}.split.test_size must be between 0 and 1")
    if int(raw["split"]["n_train"]) < 2:
        raise CardError(f"{where}.split.n_train must be at least 2")

    expected = raw.get("expected")
    if expected is not None and not isinstance(expected, dict):
        raise CardError(f"{where}.expected: expected a mapping of counts")


def load_card_file(path: str | Path) -> Card:
    """Load and validate a card from an explicit path."""
    path = Path(path)
    if not path.exists():
        raise CardError(f"no dataset card at {path}")
    data = path.read_bytes()
    raw = yaml.safe_load(data)
    validate(raw, where=str(path))
    return Card(raw=raw, path=path, sha256=sha256_bytes(data))


def load_card(dataset: str) -> Card:
    """Load the card of ``dataset`` from ``configs/ar/datasets/``."""
    card = load_card_file(cards_dir() / f"{dataset}.yaml")
    if card.name != dataset:
        raise CardError(f"{card.path}: card name {card.name!r} does not match the file name {dataset!r}")
    return card


def all_cards() -> list[Card]:
    """Every card on disk, valid or not -- used by the G1 literal scan."""
    out = []
    directory = cards_dir()
    if not directory.exists():
        return out
    for path in sorted(directory.glob("*.yaml")):
        data = path.read_bytes()
        raw = yaml.safe_load(data)
        out.append(Card(raw=raw, path=path, sha256=sha256_bytes(data)))
    return out
