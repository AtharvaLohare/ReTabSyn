"""On-policy FD preference pairs, built from the model's own generated rows.

Type III pairs (DPOFeatureAndTarget.make_fd_pair) take a REAL row and a RANDOM
wrong value. The 2026-09-27 audit found both choices miss the model's actual
errors:

  * the pretrained model already gives a random wrong value ~1e-9, so DPO
    widens a margin that was already won -- pushing it to ~1e-19 -- and the
    push lands on tokens no pair scores (a value written without its space,
    "is" dropped, "," where the row should end);
  * generated rows violate an FD far more often than real prompts predict
    (13 of ~11,100 determinant-first budget rows, 0.12%, against 0.007%
    teacher-forced), because the errors come from the model's OWN prefixes.

So a pair here is a row the model actually wrote and got wrong:

    prompt   : the model's own text up to the first cell that breaks an FD
    rejected : what the model wrote from there to the end of the row
    chosen   : the same continuation with every broken cell corrected

Both completions run to the end of the row, so the EOS TRL appends is where the
row really ends, and an NLL term on the chosen side (DPOConfig.rpo_alpha)
covers every remaining token -- " is", the space before a value, the row end --
instead of only the one cell.

Which cell is wrong depends on the order the model wrote them in. The cell that
COMPLETES the violation is the one corrected:

  * determinant written first -> the dependent is replaced by the mapped value;
  * dependent written first   -> the determinant is replaced by a training
    key that maps to the dependent already written, drawn by its count.

A row is skipped when it cannot be corrected cleanly: a multi-column
determinant written last, a dependent value no key maps to (or one that more
than MAX_KEYS_FOR_DETERMINANT_FIX keys map to), or a corrected row that still
breaks a rule.
"""

import gzip
import json
import random
from collections import Counter

import pandas as pd

from fd_metrics import format_cell
from fd_spec import canonicalize

EXCLUDED_STATUSES = ("missing_column", "all_nan", "nan_flag", "bad_number")
# A determinant is only rewritten to fit an earlier dependent when at most
# this many training keys map to that dependent value.
MAX_KEYS_FOR_DETERMINANT_FIX = 20


def parse_fields(text, columns):
    """[(column, value_text), ...] in written order, or None.

    None unless the text is exactly one "col is value" field per column, joined
    by ", " -- anything else (a repeated column, trailing junk, a value with a
    comma) cannot be rebuilt byte for byte, and a pair must match the text the
    model actually produced.
    """
    text = text.strip()
    fields = []
    for frag in text.split(", "):
        parts = frag.split(" is ", 1)
        if len(parts) != 2 or parts[0] not in columns:
            return None
        fields.append((parts[0], parts[1]))
    if len(fields) != len(columns) or len({c for c, _ in fields}) != len(columns):
        return None
    if ", ".join(f"{c} is {v}" for c, v in fields) != text:
        return None
    return fields


class OnPolicyPairBuilder:
    """Turns generated rows into (prompt, chosen, rejected) triples."""

    def __init__(self, fdset, reference, exclude_fds=(), seed=42):
        self.fdset = fdset
        self.fds = [fd for fd in fdset if fd.id not in set(exclude_fds)]
        self.dtypes = reference.dtypes.to_dict()
        # canonical value -> the value as it sits in the training frame, so a
        # correction is written exactly as training text writes that column.
        self.raw = {c: {} for c in reference.columns}
        for c in reference.columns:
            for v in pd.unique(reference[c]):
                self.raw[c].setdefault(canonicalize(v), v)
        # dependent value -> (keys mapping to it, their training counts), used
        # when the determinant was the cell written last. The replacement is
        # DRAWN by count, not taken as the most frequent key: _BMI5 has
        # thousands of keys per _BMI5CAT value, and the modal one made ~430 of
        # 962 pairs say "_BMI5 is 2663.0" -- teaching a collapse onto one value.
        self.reverse = {}
        for fd in self.fds:
            if len(fd.determinant) != 1:
                continue
            support = fdset.support[fd.id]
            rev = {}
            for key, val in fdset.mappings[fd.id].items():
                keys, weights = rev.setdefault(canonicalize(val), ([], []))
                keys.append(key[0])
                weights.append(support.get(key, 1))
            self.reverse[fd.id] = rev
        self.rng = random.Random(seed)
        self.stats = Counter()

    def text(self, column, canonical):
        return format_cell(self.raw[column].get(canonical, canonical), self.dtypes.get(column))

    def _broken(self, fd, values):
        """(key, expected) if `values` break fd, else None. Unseen keys are not breaks."""
        key = tuple(canonicalize(values[d]) for d in fd.determinant)
        mapping = self.fdset.mappings[fd.id]
        if key not in mapping or any(k is None for k in key):
            return None
        want = canonicalize(mapping[key])
        return None if canonicalize(values[fd.dependent]) == want else (key, want)

    def build(self, fields):
        cols = [c for c, _ in fields]
        pos = {c: i for i, c in enumerate(cols)}
        orig = dict(fields)
        fixed = dict(fields)
        split, fixed_fds = None, []

        for i, col in enumerate(cols):
            for fd in self.fds:
                cells = fd.determinant + (fd.dependent,)
                if col not in cells or any(pos[c] > i for c in cells):
                    continue  # this cell does not complete the rule
                broken = self._broken(fd, fixed)
                if broken is None:
                    continue
                _, want = broken
                if col == fd.dependent:
                    fixed[col] = self.text(col, want)
                    direction = "dependent_fixed"
                else:
                    have = canonicalize(fixed[fd.dependent])
                    options = self.reverse.get(fd.id, {}).get(have)
                    if options is None:
                        self.stats["skip_no_key_for_dependent"] += 1
                        return None
                    if len(options[0]) > MAX_KEYS_FOR_DETERMINANT_FIX:
                        # The dependent does not pin the determinant down:
                        # one _BMI5CAT value covers hundreds of BMIs, and any
                        # one of them ignores the weight and height already
                        # in the row. Skip rather than invent a value.
                        self.stats["skip_determinant_not_recoverable"] += 1
                        return None
                    key = self.rng.choices(options[0], weights=options[1])[0]
                    fixed[col] = self.text(col, key)
                    direction = "determinant_fixed"
                fixed_fds.append((fd.id, direction))
                if split is None:
                    split = i

        if split is None:
            self.stats["clean_row"] += 1
            return None
        if any(self._broken(fd, fixed) for fd in self.fds):
            self.stats["skip_still_broken"] += 1
            return None

        head = ", ".join(f"{c} is {orig[c]}" for c in cols[:split])
        prompt = f"{head}, {cols[split]} is" if head else f"{cols[split]} is"

        def tail(values):
            rest = "".join(f", {c} is {values[c]}" for c in cols[split + 1:])
            return f" {values[cols[split]]}{rest}"

        for fid, direction in fixed_fds:
            self.stats[f"fixed:{fid}:{direction}"] += 1
        self.stats["pairs"] += 1
        return {
            "prompt": prompt,
            "chosen": tail(fixed),
            "rejected": tail(orig),
            # Both completions run to the row end: keep TRL's EOS.
            "completion_suffix": "",
        }


def load_generated_rows(paths):
    """Texts of well-formed generated rows from *_raw.jsonl.gz files."""
    for path in paths:
        with gzip.open(path, "rt") as f:
            for line in f:
                r = json.loads(line)
                if r.get("status") in EXCLUDED_STATUSES:
                    continue
                yield r["text"]


def build_onpolicy_pairs(paths, fdset, reference, exclude_fds=(), seed=42):
    """Deduplicated on-policy pairs from every well-formed row in `paths`."""
    builder = OnPolicyPairBuilder(fdset, reference, exclude_fds, seed)
    columns = list(reference.columns)
    pairs, seen = [], set()
    for text in load_generated_rows(paths):
        builder.stats["rows"] += 1
        fields = parse_fields(text, columns)
        if fields is None:
            builder.stats["skip_unparseable"] += 1
            continue
        pair = builder.build(fields)
        if pair is None:
            continue
        sig = (pair["prompt"], pair["chosen"], pair["rejected"])
        if sig in seen:
            builder.stats["duplicate"] += 1
            builder.stats["pairs"] -= 1
            continue
        seen.add(sig)
        pairs.append(pair)
    return pairs, dict(builder.stats)
