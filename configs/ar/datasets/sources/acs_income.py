"""Convert ACSIncome (OpenML 43141, ARFF) into the CSV the acs_income card reads.

The project's reader takes CSV only, so this runs once, by hand:

    python -I configs/ar/datasets/sources/acs_income.py \
        datasets/acs_income/data/ACSIncome.arff datasets/acs_income/data/acs_income.csv

What it does, and nothing more:
  1. checks the ARFF header is the 12 attributes below, in this order;
  2. writes every value as an integer (all are whole numbers in the file; checked);
  3. adds one derived column, income = ">50K" if PINCP > 50000 else "<=50K",
     the ACSIncome task's own target (Ding et al., "Retiring Adult", NeurIPS 2021).
Code-to-word maps and column drops are done by the card, not here.
It prints the sha256 of both files for the card and the status log.
"""

import hashlib
import sys

import pandas as pd

ATTRS = ["AGEP", "COW", "SCHL", "MAR", "OCCP", "POBP", "RELP", "WKHP", "SEX", "RAC1P", "ST", "PINCP"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(src, dst):
    header, n_skip = [], 0
    with open(src) as f:
        for line in f:
            n_skip += 1
            if line.lower().startswith("@attribute"):
                header.append(line.split()[1])
            if line.lower().startswith("@data"):
                break
    if header != ATTRS:
        raise SystemExit(f"unexpected ARFF attributes: {header}")
    df = pd.read_csv(src, skiprows=n_skip, header=None, names=ATTRS)
    if df.isna().any().any():
        raise SystemExit("the ARFF has missing values; this script assumes none")
    if ((df % 1) != 0).any().any():
        raise SystemExit("the ARFF has non-integer values; this script assumes none")
    df = df.astype("int64")
    df["income"] = (df["PINCP"] > 50000).map({True: ">50K", False: "<=50K"})
    df.to_csv(dst, index=False)
    print(f"rows {len(df)}  income counts {df['income'].value_counts().to_dict()}")
    print(f"sha256 {src}: {sha256(src)}")
    print(f"sha256 {dst}: {sha256(dst)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
