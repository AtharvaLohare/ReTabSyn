"""The profiler (protocol §13 G5, S16): flags that inform a card's decisions.

    python -m assoc.profile --dataset <name>

It decides nothing. Part A looks at the whole source file, one column at a
time, for the row-level decisions (NA markers, value fixes, the target). Part B
looks at the pool only -- never the test rows -- for the column-level decisions
(types, ``text_codes``, ``drop_columns``, ``transaction_exclude``), and adds the
SMOTE check and the S42/S46 token counts.

Outputs ``results/ar/<d>/profile.md`` and ``profile.json``; inside a smoke test
(``--smoke``) they stay under ``runs/<d>/smoke/`` (§13 G10). Both record the
card's status and sha256.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from . import data as data_mod
from .augment import augmented_frame, token_report
from .cards import Card, CardError, load_card
from .data import DataError, clean_frame, pool_and_test, read_source, seed_split
from .itemize import top_value_share
from .paths import results_root, runs_root
from .runs import RunRecorder, seed_all, write_json

# Thresholds of the G5 checks.
TYPE_DISTINCT_MIN = 15          # S15: numeric dtype with more than 15 distinct values
NEAR_CONSTANT_SHARE = 0.99      # S14/G5 top-value share
DEPENDENCY_SHARE = 0.99         # G5 single-column dependency
DEPENDENCY_ROWS_PER_VALUE = 5   # G5: X must average at least this many rows per value
DETERMINATION_SCORE = 0.999     # G5 multi-column determination
LEAKAGE_SCORE = 0.99            # G5 single-column leakage
TOP_VALUES = 10                 # Part A: most frequent values per column
LARGEST_VALUES = 5              # Part A: largest distinct numeric values
LEAKAGE_BINS = 20               # G5: numeric columns in at most 20 quantile bins
FEATURE_DISTINCT_MAX = 500      # a column with more distinct values is not one-hot encoded
PROFILE_SEED = 0                # the seed whose training rows feed the SMOTE and token checks
MD_TRIVIAL_ROWS = 20            # trivial dependency rows printed in profile.md (all are in the json)


# ------------------------------------------------------------------- part A
def part_a(card: Card, repo: Path = data_mod.REPO, *, verify_sha256: bool = True) -> dict:
    """Per-column value counts on the whole source file. No two-column statistic."""
    raw = read_source(card, repo, verify_sha256=verify_sha256)
    columns: dict[str, Any] = {}
    for col in raw.columns:
        series = raw[col]
        counts = series.value_counts(dropna=True)
        n = int(len(series))
        entry: dict[str, Any] = {
            "dtype": str(series.dtype),
            "distinct": int(series.nunique(dropna=True)),
            "missing": int(series.isna().sum()),
            "missing_share": float(series.isna().mean()),
            "top_values": [
                {"value": _plain(v), "count": int(c), "share": float(c / n)}
                for v, c in counts.head(TOP_VALUES).items()
            ],
        }
        numeric = pd.to_numeric(series, errors="coerce")
        if numeric.notna().any():
            distinct = np.sort(numeric.dropna().unique())
            entry["numeric"] = {
                "parses": float(numeric.notna().mean()),
                "min": _plain(distinct[0]),
                "largest_values": [_plain(v) for v in distinct[-LARGEST_VALUES:][::-1]],
            }
        columns[str(col)] = entry

    target = card.target
    target_counts = None
    if target in raw.columns and card.target_type != "regression":
        target_counts = {
            str(k): int(v) for k, v in raw[target].value_counts(dropna=False).items()
        }
    return {
        "rows": int(len(raw)),
        "columns": columns,
        "target": target,
        "target_counts": target_counts,
        "note": "whole source file, before cleaning; the only step besides data "
                "preparation that sees rows which fall in the test split",
    }


# ------------------------------------------------------------------- part B
def _features(df: pd.DataFrame, columns: list[str], numeric: set[str]) -> tuple[pd.DataFrame, list[str]]:
    """One-hot the categorical feature columns; skip any with too many values."""
    skipped = [
        c for c in columns if c not in numeric and df[c].nunique() > FEATURE_DISTINCT_MAX
    ]
    used = [c for c in columns if c not in skipped]
    cat = [c for c in used if c not in numeric]
    return pd.get_dummies(df[used], columns=cat), skipped


def type_proposal(pool: pd.DataFrame, card: Card) -> dict:
    """S15's inference, used only to draft a card (§13 G3)."""
    out = {}
    for col in pool.columns:
        distinct = int(pool[col].nunique())
        is_num = bool(pd.api.types.is_numeric_dtype(pool[col]))
        proposal = "numeric" if (is_num and distinct > TYPE_DISTINCT_MIN) else "categorical"
        carded = "numeric" if col in set(card.numeric) else "categorical"
        out[str(col)] = {
            "dtype": str(pool[col].dtype),
            "distinct": distinct,
            "proposed": proposal,
            "card": carded,
            "agrees": proposal == carded,
        }
    return out


def top_value_shares(pool: pd.DataFrame) -> dict:
    return {
        str(col): {
            "share": float(top_value_share(pool[col])),
            "value": _plain(pool[col].value_counts().index[0]) if len(pool) else None,
            "flag": bool(top_value_share(pool[col]) >= NEAR_CONSTANT_SHARE),
        }
        for col in pool.columns
    }


def single_column_dependencies(pool: pd.DataFrame) -> list[dict]:
    """For each ordered pair (X, Y): the share of rows whose Y is the most common Y of their X."""
    n = len(pool)
    flags = []
    for x in pool.columns:
        distinct = int(pool[x].nunique())
        if distinct == 0 or n / distinct < DEPENDENCY_ROWS_PER_VALUE:
            continue
        for y in pool.columns:
            if y == x:
                continue
            sizes = pool.groupby([x, y], observed=True, dropna=False).size()
            share = float(sizes.groupby(level=0, observed=True).max().sum() / n)
            if share >= DEPENDENCY_SHARE:
                flags.append(
                    {"determines": str(x), "determined": str(y), "share": share,
                     "x_values": distinct}
                )
    return flags


def multi_column_determination(pool: pd.DataFrame, numeric: set[str]) -> dict:
    """A tree on half the pool predicting each column from all the others (G5)."""
    a, b = train_test_split(pool, test_size=0.5, random_state=0)
    scores: dict[str, dict] = {}
    for y in pool.columns:
        xs = [c for c in pool.columns if c != y]
        xa, skipped = _features(a, xs, numeric)
        xb, _ = _features(b, xs, numeric)
        xb = xb.reindex(columns=xa.columns, fill_value=0)
        if y in numeric:
            model = DecisionTreeRegressor(random_state=0, min_samples_leaf=5).fit(xa, a[y])
            kind, score = "R2", float(r2_score(b[y], model.predict(xb)))
        else:
            model = DecisionTreeClassifier(random_state=0, min_samples_leaf=5).fit(xa, a[y])
            kind = "accuracy"
            score = float((model.predict(xb) == b[y].to_numpy()).mean())
        scores[str(y)] = {
            "metric": kind,
            "score": score,
            "flag": bool(score >= DETERMINATION_SCORE),
            "features_skipped": skipped,
        }
    return scores


def _target_vector(pool: pd.DataFrame, card: Card):
    """The target as the leakage check uses it, with the card's target type."""
    target = pool[card.target]
    if card.target_type == "regression":
        return pd.to_numeric(target).to_numpy(dtype=float), None
    if card.target_type == "binary":
        return (target.astype(str) == str(card.positive_class)).astype(int).to_numpy(), None
    classes = card.class_order or sorted({str(v) for v in target.unique()})
    return target.astype(str).to_numpy(), [str(c) for c in classes]


def single_column_leakage(pool: pd.DataFrame, card: Card, numeric: set[str]) -> dict:
    """The target predicted from one column alone, in sample (G5)."""
    y, classes = _target_vector(pool, card)
    out: dict[str, dict] = {}
    for col in pool.columns:
        if col == card.target:
            continue
        values = pool[col]
        if col in numeric:
            values = pd.qcut(values, LEAKAGE_BINS, labels=False, duplicates="drop")
        key = values.to_numpy()
        try:
            if card.target_type == "regression":
                pred = pd.Series(y, index=pool.index).groupby(key).transform("mean").to_numpy()
                metric, score = "R2", float(r2_score(y, pred))
            elif card.target_type == "binary":
                pred = pd.Series(y, index=pool.index).groupby(key).transform("mean").to_numpy()
                metric, score = "AUROC", float(roc_auc_score(y, pred))
            else:
                aucs = []
                for cls in classes:
                    yc = (y == cls).astype(int)
                    if yc.sum() in (0, len(yc)):
                        continue
                    pred = pd.Series(yc, index=pool.index).groupby(key).transform("mean").to_numpy()
                    aucs.append(roc_auc_score(yc, pred))
                metric, score = "macro AUROC", float(np.mean(aucs)) if aucs else float("nan")
        except ValueError as exc:                    # a degenerate column, not a failure
            out[str(col)] = {"metric": None, "score": None, "flag": False, "error": str(exc)}
            continue
        out[str(col)] = {
            "metric": metric,
            "score": score,
            "flag": bool(score is not None and score >= LEAKAGE_SCORE),
        }
    return out


def smote_check(
    card: Card, pool: pd.DataFrame, repo: Path = data_mod.REPO, *, with_text_codes: bool = True
) -> dict:
    """Share of SMOTE values that never occur in the training rows, per categorical column."""
    train, _, _ = seed_split(pool, card, PROFILE_SEED)
    augmented, synthetic = augmented_frame(train, PROFILE_SEED)
    per_column = {}
    for col in train.columns:
        if pd.api.types.is_numeric_dtype(train[col]) and col in set(card.numeric):
            continue
        real = set(train[col].astype(str))
        made = synthetic[col].astype(str)
        unseen = float((~made.isin(real)).mean()) if len(made) else float("nan")
        per_column[str(col)] = {
            "unseen_share": unseen,
            "examples": [
                _plain(v) for v in made[~made.isin(real)].unique()[:5]
            ],
        }
    return {
        "seed": PROFILE_SEED,
        "train_rows": int(len(train)),
        "smote_rows": int(len(synthetic)),
        "augmented_rows": int(len(augmented)),
        "text_codes_applied": bool(with_text_codes and card.text_codes),
        "integer_columns": [
            str(c) for c in train.columns if str(train[c].dtype) in ("int64", "int32", "int16", "int8")
        ],
        "per_column": per_column,
        "worst": max(
            ((c, v["unseen_share"]) for c, v in per_column.items()),
            key=lambda kv: (kv[1] if kv[1] == kv[1] else -1),
            default=(None, None),
        ),
    }


def _card_without_text_codes(card: Card) -> Card:
    raw = dict(card.raw)
    raw["text_codes"] = []
    return Card(raw=raw, path=card.path, sha256=card.sha256)


def part_b(
    card: Card,
    repo: Path = data_mod.REPO,
    *,
    verify_sha256: bool = True,
    with_tokens: bool = True,
) -> dict:
    """Every column-level check, on the pool only."""
    clean, counts = clean_frame(card, repo, verify_sha256=verify_sha256)
    pool, test = pool_and_test(clean, card)
    numeric = set(card.numeric)
    out: dict[str, Any] = {
        "counts": {**counts, "pool_rows": int(len(pool)), "test_rows": int(len(test))},
        "types": type_proposal(pool, card),
        "top_value_shares": top_value_shares(pool),
        "dependencies": single_column_dependencies(pool),
        "determination": multi_column_determination(pool, numeric),
        "leakage": single_column_leakage(pool, card, numeric),
        "smote": {
            ("with_text_codes" if card.text_codes else "as_carded"): smote_check(card, pool, repo)
        },
        "note": "the pool only; the test rows are never read here",
    }
    if card.text_codes:
        plain = _card_without_text_codes(card)
        clean_plain, _ = clean_frame(plain, repo, verify_sha256=False)
        pool_plain, _ = pool_and_test(clean_plain, plain)
        out["smote"]["without_text_codes"] = smote_check(plain, pool_plain, repo,
                                                         with_text_codes=False)
    if with_tokens:
        train, _, _ = seed_split(pool, card, PROFILE_SEED)
        augmented, _ = augmented_frame(train, PROFILE_SEED)
        out["tokens"] = token_report(augmented)
    return out


# --------------------------------------------------------------- reporting
def _split_dependencies(b: dict) -> tuple[list[dict], list[dict]]:
    """Separate dependency flags whose right-hand column is near-constant (trivial)."""
    shares = b["top_value_shares"]
    trivial = [d for d in b["dependencies"] if shares[d["determined"]]["flag"]]
    real = [d for d in b["dependencies"] if not shares[d["determined"]]["flag"]]
    return trivial, real


def recommendations(card: Card, b: dict) -> list[str]:
    """What the flags suggest. The user decides (§13 G5)."""
    lines: list[str] = []
    disagree = [c for c, v in b["types"].items() if not v["agrees"]]
    for col in disagree:
        v = b["types"][col]
        lines.append(
            f"type of `{col}`: the card says {v['card']}, S15 proposes {v['proposed']} "
            f"(dtype {v['dtype']}, {v['distinct']} distinct values in the pool)"
        )
    for col, v in b["top_value_shares"].items():
        if v["flag"]:
            lines.append(
                f"near-constant column `{col}`: top value {v['value']!r} covers "
                f"{v['share']:.3f} of the pool; S14 drops it from the transaction view"
            )
    trivial, real = _split_dependencies(b)
    for dep in real:
        lines.append(
            f"dependency `{dep['determines']}` -> `{dep['determined']}` "
            f"(share {dep['share']:.4f}, {dep['x_values']} values): consider transaction_exclude"
        )
    if trivial:
        determined = sorted({d["determined"] for d in trivial})
        lines.append(
            f"{len(trivial)} further dependency flags are trivial: their right-hand column is "
            f"near-constant, so almost any column \"determines\" it "
            f"({', '.join('`%s`' % c for c in determined)}). S14 drops such a column from the "
            f"transaction view by itself; the full list is in profile.json"
        )
    for col, v in b["determination"].items():
        if v["flag"]:
            lines.append(
                f"`{col}` is determined by the other columns ({v['metric']} {v['score']:.4f}): "
                f"consider transaction_exclude"
            )
    for col, v in b["leakage"].items():
        if v["flag"]:
            lines.append(
                f"leakage: `{col}` alone predicts the target ({v['metric']} {v['score']:.3f}): "
                f"consider drop_columns"
            )
    for key, check in b["smote"].items():
        for col, v in check["per_column"].items():
            if v["unseen_share"] == v["unseen_share"] and v["unseen_share"] > 0:
                lines.append(
                    f"SMOTE ({key}) invents values in `{col}`: {v['unseen_share']:.3f} of SMOTE "
                    f"rows carry a value no training row has, e.g. {v['examples'][:3]}; "
                    f"consider text_codes"
                )
    tokens = b.get("tokens")
    if tokens and not tokens["fits_context"]:
        lines.append(
            f"context limit (S46): max_length {tokens['max_length']} exceeds "
            f"{tokens['gpt2_context']}; stop and ask before any GPU job"
        )
    return lines


def to_markdown(card: Card, a: dict, b: dict, recs: list[str]) -> str:
    L: list[str] = []
    L.append(f"# Profile: {card.name}")
    L.append("")
    L.append(f"- card: `{card.path.name}`, status **{card.status}**, sha256 `{card.sha256[:16]}…`")
    L.append(f"- role: {card.role}; target `{card.target}` ({card.target_type})")
    L.append(f"- source rows: {a['rows']:,}; pool {b['counts']['pool_rows']:,}; "
             f"test {b['counts']['test_rows']:,} (never read in Part B)")
    L.append("- the profiler decides nothing (protocol §13 G5): every line below is a flag.")
    L.append("")

    L.append("## Recommendations and flags")
    L.append("")
    if recs:
        L.extend(f"{i}. {line}" for i, line in enumerate(recs, 1))
    else:
        L.append("No flag: every check is inside its threshold.")
    L.append("")

    L.append("## Part A: the whole source file, one column at a time")
    L.append("")
    L.append("| column | dtype | distinct | missing | top values (share) | min | 5 largest |")
    L.append("|---|---|---|---|---|---|---|")
    for col, v in a["columns"].items():
        top = "; ".join(f"{e['value']!r} {e['share']:.3f}" for e in v["top_values"][:5])
        num = v.get("numeric") or {}
        largest = ", ".join(str(x) for x in num.get("largest_values", []))
        L.append(
            f"| `{col}` | {v['dtype']} | {v['distinct']} | {v['missing']} "
            f"({v['missing_share']:.4f}) | {top} | {num.get('min', '')} | {largest} |"
        )
    L.append("")
    if a["target_counts"]:
        L.append(f"Target `{a['target']}` in the whole source file: " + ", ".join(
            f"{k} {v:,}" for k, v in a["target_counts"].items()))
        L.append("")

    L.append("## Part B: the pool only")
    L.append("")
    L.append("### Types (S15 proposal) and top-value shares (S14)")
    L.append("")
    L.append("| column | dtype | distinct | proposed | card | top-value share |")
    L.append("|---|---|---|---|---|---|")
    for col, v in b["types"].items():
        share = b["top_value_shares"][col]["share"]
        mark = "" if v["agrees"] else " **differs**"
        L.append(
            f"| `{col}` | {v['dtype']} | {v['distinct']} | {v['proposed']}{mark} | {v['card']} "
            f"| {share:.4f}{' **flag**' if share >= NEAR_CONSTANT_SHARE else ''} |"
        )
    L.append("")

    L.append("### Single-column dependencies (share ≥ 0.99)")
    L.append("")
    trivial, real = _split_dependencies(b)
    if b["dependencies"]:
        L.append(f"{len(real)} flags with a right-hand column that is not near-constant, "
                 f"{len(trivial)} trivial ones (a near-constant Y is \"determined\" by almost "
                 f"any X; S14 drops it anyway). The complete list is in `profile.json`.")
        L.append("")
        L.append("| X | Y | share | values of X | trivial |")
        L.append("|---|---|---|---|---|")
        for dep in real + trivial[:MD_TRIVIAL_ROWS]:
            mark = "trivial" if b["top_value_shares"][dep["determined"]]["flag"] else ""
            L.append(f"| `{dep['determines']}` | `{dep['determined']}` | {dep['share']:.4f} "
                     f"| {dep['x_values']} | {mark} |")
        if len(trivial) > MD_TRIVIAL_ROWS:
            L.append(f"| … | … | … | … | {len(trivial) - MD_TRIVIAL_ROWS} more trivial flags |")
    else:
        L.append("None.")
    L.append("")

    L.append("### Multi-column determination (flag ≥ 0.999)")
    L.append("")
    L.append("| column | metric | score | flag |")
    L.append("|---|---|---|---|")
    for col, v in sorted(b["determination"].items(), key=lambda kv: -kv[1]["score"]):
        L.append(f"| `{col}` | {v['metric']} | {v['score']:.4f} | {'FLAG' if v['flag'] else ''} |")
    L.append("")

    L.append("### Single-column leakage for the target (flag ≥ 0.99)")
    L.append("")
    L.append("| column | metric | score | flag |")
    L.append("|---|---|---|---|")
    ranked = sorted(
        b["leakage"].items(), key=lambda kv: -(kv[1]["score"] if kv[1]["score"] is not None else -1)
    )
    for col, v in ranked:
        score = "" if v["score"] is None else f"{v['score']:.3f}"
        L.append(f"| `{col}` | {v['metric'] or ''} | {score} | {'FLAG' if v['flag'] else ''} |")
    L.append("")

    L.append("### SMOTE check (seed 0 training rows, protocol §6 step 1)")
    L.append("")
    for key, check in b["smote"].items():
        L.append(f"**{key.replace('_', ' ')}** — {check['train_rows']} real + "
                 f"{check['smote_rows']} SMOTE rows; integer columns: "
                 f"{', '.join('`%s`' % c for c in check['integer_columns']) or 'none'}")
        L.append("")
        L.append("| column | share of SMOTE values never seen in the training rows | examples |")
        L.append("|---|---|---|")
        for col, v in check["per_column"].items():
            L.append(f"| `{col}` | {v['unseen_share']:.4f} | "
                     f"{', '.join(str(x) for x in v['examples'][:3])} |")
        L.append("")

    tokens = b.get("tokens")
    if tokens:
        L.append("### GPT-2 token counts (S42, S46)")
        L.append("")
        L.append(f"- augmented rows: {tokens['rows']:,}")
        L.append(f"- longest serialized row: {tokens['longest_row_tokens']} tokens "
                 f"(median {tokens['median_row_tokens']:.0f})")
        L.append(f"- S42 `max_length` = ceil(1.3 × longest) = **{tokens['max_length']}**; "
                 f"GPT-2 context {tokens['gpt2_context']} → "
                 f"{'fits' if tokens['fits_context'] else 'DOES NOT FIT (S46: stop and ask)'}")
        L.append("")
    return "\n".join(L) + "\n"


def _plain(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if value is None or isinstance(value, (int, float, str, bool)):
        return value
    return str(value)


# ------------------------------------------------------------------ driver
def profile_dir(card: Card, *, smoke: bool) -> Path:
    if smoke:
        return runs_root() / card.name / "smoke" / "profile"
    return results_root() / card.name


def run(
    card: Card,
    *,
    smoke: bool = False,
    verify_sha256: bool = True,
    with_tokens: bool = True,
    repo: Path | None = None,
) -> dict:
    """Run both parts, write ``profile.json`` and ``profile.md``, return the payload."""
    repo_root = Path(repo) if repo is not None else data_mod.REPO
    seeded = seed_all(PROFILE_SEED)
    out_dir = profile_dir(card, smoke=smoke)
    base = runs_root() / card.name
    run_dir = (base / "smoke" / "profile_run") if smoke else (base / "profile_run")
    recorder = RunRecorder(
        run_dir,
        card=card,
        config={"smoke": smoke, "card": str(card.path), "with_tokens": with_tokens,
                "seed": PROFILE_SEED},
        seeds={"seed_all": seeded},
        force=True,
    )
    for entry in card.source_files:
        path = Path(entry["path"])
        recorder.add_input(path if path.is_absolute() else repo_root / path)

    a = part_a(card, repo_root, verify_sha256=verify_sha256)
    b = part_b(card, repo_root, verify_sha256=False, with_tokens=with_tokens)
    recs = recommendations(card, b)
    payload = {
        "dataset": card.name,
        "card": {"path": str(card.path), "status": card.status, "sha256": card.sha256,
                 "role": card.role},
        "label": "SMOKE" if smoke else "PROFILE (flags only; the profiler decides nothing)",
        "thresholds": {
            "type_distinct_min": TYPE_DISTINCT_MIN,
            "near_constant_share": NEAR_CONSTANT_SHARE,
            "dependency_share": DEPENDENCY_SHARE,
            "dependency_rows_per_value": DEPENDENCY_ROWS_PER_VALUE,
            "determination_score": DETERMINATION_SCORE,
            "leakage_score": LEAKAGE_SCORE,
            "leakage_bins": LEAKAGE_BINS,
            "feature_distinct_max": FEATURE_DISTINCT_MAX,
        },
        "part_a": a,
        "part_b": b,
        "recommendations": recs,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = write_json(out_dir / "profile.json", payload)
    md_path = out_dir / "profile.md"
    md_path.write_text(to_markdown(card, a, b, recs))
    recorder.add_output(json_path)
    recorder.add_output(md_path)
    recorder.note("profile", {"recommendations": recs, "outputs": [str(json_path), str(md_path)]})
    recorder.finish()

    print(f"[ok] {card.name}: profile written to {md_path}")
    if recs:
        print(f"[flags] {len(recs)}:")
        for i, line in enumerate(recs, 1):
            print(f"  {i}. {line}")
    else:
        print("[flags] none")
    return payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Profile a dataset to inform its card.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--smoke", action="store_true", help="write under runs/<d>/smoke/")
    parser.add_argument("--no-tokens", action="store_true",
                        help="skip the GPT-2 token counts (no tokenizer available)")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        run(card, smoke=args.smoke, with_tokens=not args.no_tokens)
    except (CardError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
