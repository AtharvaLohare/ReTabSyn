"""Convert a plain ARFF file (no sparse rows, no missing values) into the CSV a dataset card reads.

The project's reader takes CSV only. Used once, by hand, for bean (UCI 602) and churn (OpenML 46911):

    python -I configs/ar/datasets/sources/arff_to_csv.py \
        datasets/bean/data/Dry_Bean_Dataset.arff datasets/bean/data/bean.csv
    python -I configs/ar/datasets/sources/arff_to_csv.py \
        datasets/churn/data/Bank_Customer_Churn.arff datasets/churn/data/churn.csv

What it does, and nothing more:
  1. takes the column names from the @attribute lines, in order;
  2. reads the @data section as CSV (values unchanged, nominal values unquoted);
  3. refuses a file with missing values ("?") or a row of the wrong width.
Code-to-word maps and column drops are done by the card, not here.
It prints the row count and the sha256 of both files for the card and the status log.
"""

import hashlib
import sys

import pandas as pd


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(src, dst):
    names, n_skip = [], 0
    with open(src, encoding="utf-8") as f:
        for line in f:
            n_skip += 1
            low = line.strip().lower()
            if low.startswith("@attribute"):
                names.append(line.split()[1].strip("'\""))
            if low.startswith("@data"):
                break
    df = pd.read_csv(src, skiprows=n_skip, header=None, names=names, quotechar="'",
                     skipinitialspace=True, na_values=["?"], keep_default_na=False, dtype=str)
    if df.isna().any().any():
        raise SystemExit("the ARFF has missing values or short rows; this script assumes none")
    df.to_csv(dst, index=False)
    print(f"rows {len(df)}  columns {list(df.columns)}")
    print(f"last column counts {df[names[-1]].value_counts().to_dict()}")
    print(f"sha256 {src}: {sha256(src)}")
    print(f"sha256 {dst}: {sha256(dst)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
