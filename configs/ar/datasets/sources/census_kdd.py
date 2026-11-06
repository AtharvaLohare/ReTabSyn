"""Extract Census-Income KDD's adult rows into the file the census_kdd card reads.

UCI ships census.tar.gz inside a zip, which the project's reader cannot open, so this
runs once, by hand:

    python -I configs/ar/datasets/sources/census_kdd.py \
        datasets/census_kdd/data/census_income_kdd.zip datasets/census_kdd/data/census_kdd_adults.csv

What it does, and nothing more:
  1. reads census-income.data, then census-income.test, from census.tar.gz in the zip;
  2. keeps the lines whose first field (age) is 18 or more, byte for byte, in that order
     (the user, 2026-11-05: "keep adults only"; under 18 most columns read "Not in universe");
  3. checks every line has the 42 fields of census-income.names (40 attributes, the
     instance weight, the income label).
No header is added and no value is changed; the card reads the file as UCI wrote it.
It prints the sha256 of the zip and of the output for the card and the status log.
"""

import hashlib
import io
import sys
import tarfile
import zipfile

MEMBERS = ["census-income.data", "census-income.test"]
N_FIELDS = 42
MIN_AGE = 18


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def main(src, dst):
    with open(src, "rb") as f:
        zip_bytes = f.read()
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        tar_bytes = zf.read("census.tar.gz")
    kept, counts = [], {}
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tf:
        for name in MEMBERS:
            lines = tf.extractfile(name).read().splitlines(keepends=True)
            n_kept = 0
            for line in lines:
                if not line.strip():
                    continue
                fields = line.split(b",")
                if len(fields) != N_FIELDS:
                    raise SystemExit(f"{name}: a line has {len(fields)} fields, not {N_FIELDS}")
                if int(fields[0]) >= MIN_AGE:
                    kept.append(line)
                    n_kept += 1
            counts[name] = (len(lines), n_kept)
    out = b"".join(kept)
    with open(dst, "wb") as f:
        f.write(out)
    for name, (n_all, n_kept) in counts.items():
        print(f"{name}: {n_all} lines, {n_kept} kept (age >= {MIN_AGE})")
    print(f"rows written {len(kept)}")
    print(f"sha256 {src}: {sha256_bytes(zip_bytes)}")
    print(f"sha256 {dst}: {sha256_bytes(out)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
