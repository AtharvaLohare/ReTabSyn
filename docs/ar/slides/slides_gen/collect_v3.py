"""Deck 3 data: every number the project deck draws, read from the scored runs (ACTUAL).

Writes docs/ar/slides/deck/data_v3.json. Nothing is typed in by hand: metrics come from
runs/<d>/phase1/scores/<label>_s{0,1,2}/summary.json and score.json, D3's repeat draws from
results/ar/<d>/phase2/posthoc_efficiency.csv, dataset facts from the dataset cards.
Run from anywhere: python docs/ar/slides/slides_gen/collect_v3.py
"""
import csv, json, os
import yaml

REPO = "/u/student/2023/es23btech11010/ReTabSyn"
OUT = REPO + "/docs/ar/slides/deck/data_v3.json"
SETTINGS = [  # id, display name, training data
    ("adult", "Adult", "1,000 + SMOTE"), ("bank", "Bank", "1,000 + SMOTE"), ("hotel", "Hotel", "1,000 + SMOTE"),
    ("acs_income", "ACS Income", "1,000 + SMOTE"), ("census_kdd", "Census-KDD", "1,000 + SMOTE"),
    ("mushroom", "Mushroom", "1,000 + SMOTE"), ("adult_n6000", "Adult, 6k", "6,000 real"), ("bank_n6000", "Bank, 6k", "6,000 real")]
LABELS = {"floor": "floor_and_real", "A": "A_model", "B": "B_model", "C": "C_model", "C20": "C_greedy20_model", "D3": "D3"}
KEYS = {"target": "target_wMAE", "heldout": "heldout_wMAE", "exaggeration": "target_exaggeration",
        "retention": "target_exception_retention", "hardening": "target_hardening_rate", "utility": "primary_utility",
        "parse": "parse_failure_rate", "n_target": "target_n_rules", "n_heldout": "heldout_n_rules"}
EXAMPLES = ["{marital-status=Married-civ-spouse} -> {sex=Male}", "{marital-status=Divorced} -> {sex=Female}",
            "{age=<26, marital-status=Never-married} -> {relationship=Own-child}"]


def summary(d, lab, s):
    p = f"{REPO}/runs/{d}/phase1/scores/{lab}_s{s}"
    if not (os.path.exists(p + "/DONE") and os.path.exists(p + "/summary.json")):
        return None
    return json.load(open(p + "/summary.json"))


data = {"source": "runs/<d>/phase1/scores/<label>_s{0,1,2}/summary.json (ACTUAL, model setting)", "settings": [], "metrics": {}, "facts": {}, "d3_repeat": {}}
for d, name, train in SETTINGS:
    data["settings"].append({"id": d, "name": name, "train": train})
    M = {}
    for k, lab in LABELS.items():
        runs = [summary(d, lab, s) for s in range(3)]
        if any(r is None for r in runs):
            M[k] = None
            continue
        M[k] = {key: [r.get(src) for r in runs] for key, src in KEYS.items()}
    data["metrics"][d] = M
    card = yaml.safe_load(open(f"{REPO}/configs/ar/datasets/{d}.yaml"))
    ex = card["expected"]
    data["facts"][d] = {"clean_rows": ex["clean_rows"], "test_rows": ex["test_rows"], "pool_rows": ex["pool_rows"],
                        "columns": len(card["columns"]) - len(card.get("drop_columns") or []),
                        "n_train": card["split"]["n_train"], "n_aug": card["split"].get("n_aug")}
    eff = f"{REPO}/results/ar/{d}/phase2/posthoc_efficiency.csv"
    if os.path.exists(eff):
        data["d3_repeat"][d] = [float(r["duplicate_share"]) for r in csv.DictReader(open(eff)) if r["table"] == "D3"]

ex = []
for rule in EXAMPLES:
    e = {"rule": rule, "seed": 0}
    for k, lab in (("real_test", "floor_and_real"), ("A", "A_model"), ("B", "B_model"), ("C20", "C_greedy20_model")):
        per = json.load(open(f"{REPO}/runs/adult/phase1/scores/{lab}_s0/score.json"))["per_rule"]["target"]
        row = next(r for r in per if r["rule"] == rule)
        if k == "real_test":
            e["real_test"], e["t_train"], e["base_test"] = row["test"]["conf"], row["target_train"], row["test"]["base"]
        else:
            e[k] = row["table"]["conf"]
    ex.append(e)
data["examples_adult_s0"] = ex

json.dump(data, open(OUT, "w"), indent=1)
print("wrote", OUT, {d: [k for k, v in data["metrics"][d].items() if v is not None] for d, _, _ in SETTINGS})
