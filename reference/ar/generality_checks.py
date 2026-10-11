"""Generic-rule checks on Adult (REFERENCE numbers for protocol.md section 13).

Reproduces the Adult values quoted in status.md section 2.1 ("Generic-rule checks on Adult"):
  1. S14 near-constant rule: highest top-value share among the 13 transaction columns,
     on the 1,000 training rows of seeds 0-2.
  2. S15 type inference: distinct values of Adult's numeric columns (pool and training rows).
  3. Profiler part B on the pool (protocol 13, G5):
     - single-column dependencies (share >= 0.99 with >= 5 rows per X value);
     - multi-column determination (decision tree on half the pool, scored on the other half);
     - single-column leakage AUROC for the target.

Usage (same layout as the other reference scripts): python generality_checks.py
Expects data/adult-all.csv relative to the working directory, and assoc_audit.py importable.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import r2_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

import assoc_audit as aa

EXCLUDE = {"fnlwgt", "education-num"}
NUMERIC = set(aa.ADULT_NUMERIC)
TARGET = aa.ADULT_LABEL


def near_constant(df):
    print("1. S14: highest top-value share among transaction columns (1,000 training rows)")
    for s in (0, 1, 2):
        train, _, _, _ = aa.make_splits(df, seed=s)
        shares = {c: train[c].value_counts(normalize=True).iloc[0] for c in train.columns if c not in EXCLUDE}
        col = max(shares, key=shares.get)
        print(f"   seed {s}: {col} {shares[col]:.3f}  (columns at >= 0.99: {[c for c, v in shares.items() if v >= 0.99]})")


def type_inference(df, pool):
    print("2. S15: distinct values of the numeric columns (inferred numeric if > 15)")
    print("   pool:", {c: pool[c].nunique() for c in aa.ADULT_NUMERIC})
    for s in (0, 1, 2):
        train, _, _, _ = aa.make_splits(df, seed=s)
        print(f"   seed {s} training rows:", {c: train[c].nunique() for c in aa.ADULT_NUMERIC})


def dependencies(pool):
    print("3a. Single-column dependencies on the pool (share >= 0.99, >= 5 rows per X value)")
    n = len(pool)
    for x in pool.columns:
        rows_per_value = n / pool[x].nunique()
        if rows_per_value < 5:
            continue
        g = pool.groupby(x, observed=True)
        for y in pool.columns:
            if y == x:
                continue
            share = g[y].agg(lambda s: s.value_counts().iloc[0]).sum() / n
            if share >= 0.99:
                print(f"   {x} -> {y}: share {share:.4f}, {pool[x].nunique()} values of {x}")


def determination(pool):
    print("3b. Multi-column determination (tree on half the pool, scored on the other half; flag >= 0.999)")
    a, b = train_test_split(pool, test_size=0.5, random_state=0)
    scores = {}
    for y in pool.columns:
        xs = [c for c in pool.columns if c != y]
        cat = [c for c in xs if c not in NUMERIC]
        xa = pd.get_dummies(a[xs], columns=cat)
        xb = pd.get_dummies(b[xs], columns=cat).reindex(columns=xa.columns, fill_value=0)
        if y in NUMERIC:
            m = DecisionTreeRegressor(random_state=0, min_samples_leaf=5).fit(xa, a[y])
            scores[y] = ("R2", r2_score(b[y], m.predict(xb)))
        else:
            m = DecisionTreeClassifier(random_state=0, min_samples_leaf=5).fit(xa, a[y])
            scores[y] = ("accuracy", float((m.predict(xb) == b[y].to_numpy()).mean()))
    for y, (kind, v) in sorted(scores.items(), key=lambda kv: -kv[1][1]):
        print(f"   {y}: {kind} {v:.4f}{'  FLAG' if v >= 0.999 else ''}")


def leakage(pool):
    print("3c. Single-column leakage for the target (in-sample AUROC; numeric columns in <= 20 quantile bins)")
    y = (pool[TARGET] == ">50K").astype(int).to_numpy()
    out = {}
    for x in pool.columns:
        if x == TARGET:
            continue
        v = pool[x]
        if x in NUMERIC:
            v = pd.qcut(v, 20, labels=False, duplicates="drop")
        p = pd.Series(y, index=pool.index).groupby(v.to_numpy()).transform("mean").to_numpy()
        out[x] = roc_auc_score(y, p)
    for x, v in sorted(out.items(), key=lambda kv: -kv[1]):
        print(f"   {x}: {v:.3f}{'  FLAG' if v >= 0.99 else ''}")


def main():
    df = aa.load_adult("data/adult-all.csv")
    pool, test = train_test_split(df, test_size=0.2, random_state=42)
    print(f"clean {len(df)}, pool {len(pool)}, test {len(test)} (the test rows are not used below)")
    near_constant(df)
    type_inference(df, pool)
    dependencies(pool)
    determination(pool)
    leakage(pool)


if __name__ == "__main__":
    main()
