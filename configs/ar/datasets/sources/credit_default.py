"""Convert Default of Credit Card Clients (OpenML 42477, ARFF) into the CSV the credit_default card reads.

The project's reader takes CSV only, and UCI ships this dataset as .xls, so the OpenML copy
(the same 30,000 rows, CC0, md5 4efbcc48d388c8cff428950006198b4e) is converted once, by hand:

    python -I configs/ar/datasets/sources/credit_default.py \
        datasets/credit_default/data/default-of-credit-card-clients.arff \
        datasets/credit_default/data/credit_default.csv

What it does, and nothing more:
  1. checks the ARFF header is OpenML's 25 attributes (id, x1 ... x23, y), in this order;
  2. writes every value as an integer (all are whole numbers in the file; checked);
  3. renames the columns to UCI's names (Yeh and Lien 2009): ID, LIMIT_BAL, SEX, EDUCATION,
     MARRIAGE, AGE, PAY_0, PAY_2 ... PAY_6, BILL_AMT1 ... 6, PAY_AMT1 ... 6, and
     default_next_month for y.
Code-to-word maps and column drops are done by the card, not here.
It prints the sha256 of both files for the card and the status log.
"""

import hashlib
import sys

import pandas as pd

ATTRS = ["id"] + [f"x{i}" for i in range(1, 24)] + ["y"]
NAMES = (["ID", "LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE",
          "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
         + [f"BILL_AMT{i}" for i in range(1, 7)] + [f"PAY_AMT{i}" for i in range(1, 7)]
         + ["default_next_month"])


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
    df.columns = NAMES
    df.to_csv(dst, index=False)
    print(f"rows {len(df)}  target counts {df['default_next_month'].value_counts().to_dict()}")
    print(f"sha256 {src}: {sha256(src)}")
    print(f"sha256 {dst}: {sha256(dst)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
