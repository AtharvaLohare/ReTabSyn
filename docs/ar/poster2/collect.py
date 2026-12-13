"""Collect every number the A1 poster draws into poster_data.json (all ACTUAL).

Source: runs/<dataset>/phase1/scores/<label>_s{0,1,2}/score.json, one folder per
(model, seed), each holding DONE. Setting: ReTabSyn's own, 1,000 real training rows
+ 5,000 SMOTE rows, 10,000-row tables sampled at temperature 1.0 ("model" setting).

Models:  floor = the 1,000 real training rows themselves, scored like a table
         A     = GReaT (ReTabSyn's base model, before RL)
         B     = ReTabSyn (GReaT + its DPO stage)
         C     = CalibTabSyn, our calibration stage trained on 20 target relationships
                 (label C_greedy20_model); it is scored on every target relationship.

Datasets: the four with the largest repair share at this setting (user, 2026-11-09).

Run from the repo root:  python docs/ar/poster2/collect.py
"""
import json
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATASETS = [("adult", "Adult", "census income, 1994"), ("bank", "Bank Marketing", "bank telemarketing calls"),
            ("census_kdd", "Census-KDD", "US census, 1994-95"), ("acs_income", "ACS Income", "US census, 2018")]
LABELS = {"floor": "floor_and_real", "A": "A_model", "B": "B_model", "C": "C_greedy20_model"}
SEEDS = (0, 1, 2)


def score(d, label, s):
    f = ROOT / "runs" / d / "phase1" / "scores" / f"{label}_s{s}"
    if not (f / "DONE").exists():
        raise SystemExit(f"not finished (no DONE): {f}")
    return json.loads((f / "score.json").read_text())


out = {"datasets": []}
for d, name, domain in DATASETS:
    card = yaml.safe_load((ROOT / "configs/ar/datasets" / f"{d}.yaml").read_text())
    ds = dict(key=d, name=name, domain=domain, rows=card["expected"]["clean_rows"],
              test_rows=card["expected"]["test_rows"],
              columns=len(card["columns"]) - len(card.get("drop_columns") or []), seeds=[])
    for s in SEEDS:
        sc = {k: score(d, lab, s) for k, lab in LABELS.items()}
        seed = dict(seed=s, train_rows=sc["B"]["train_rows"], metrics={}, rules=[])
        for k, x in sc.items():
            t, h = x["association"]["target"], x["association"]["heldout"]
            seed["metrics"][k] = dict(E=t["wMAE"], E_held=h["wMAE"], exaggeration=t["exaggeration"],
                                      hardening=t["hardening_rate"], exceptions=t["exception_retention"],
                                      n_rules=t["n_rules"], n_held=h["n_rules"],
                                      auroc=(x.get("utility") or {}).get("primary"),
                                      malformed=(x.get("sampling") or {}).get("parse_failure_rate"),
                                      rows=x["rows"])
        # one record per relationship: real strength on the sealed test split and each table's strength
        for grp in ("target", "heldout"):
            per = {k: {r["rule"]: r for r in sc[k]["per_rule"][grp]} for k in sc}
            for rule, r in per["B"].items():
                rec = dict(rule=rule, group=grp, real=r["test"]["conf"], w=r["test"]["w"], base=r["test"]["base"],
                           train=r.get("target_train"))
                for k in sc:
                    rec[k] = ((per[k].get(rule) or {}).get("table") or {}).get("conf")
                seed["rules"].append(rec)
        ds["seeds"].append(seed)
    out["datasets"].append(ds)

# headline numbers, recomputed from the unrounded per-seed values
def gap(seed, k="C", m="E"):
    M = seed["metrics"]
    return (M["B"][m] - M[k][m]) / (M["B"][m] - M["floor"][m])


summ = []
for ds in out["datasets"]:
    S = ds["seeds"]
    mean = lambda k, m: (None if any(s["metrics"][k][m] is None for s in S)
                         else float(np.mean([s["metrics"][k][m] for s in S])))
    summ.append(dict(name=ds["name"],
                     repair=float(np.mean([gap(s) for s in S])), repair_seeds=[gap(s) for s in S],
                     repair_held=float(np.mean([gap(s, m="E_held") for s in S])),
                     **{f"{m}_{k}": mean(k, m) for k in LABELS for m in
                        ("E", "E_held", "exaggeration", "hardening", "exceptions", "auroc", "malformed")},
                     n_rules=[s["metrics"]["B"]["n_rules"] for s in S],
                     n_held=[s["metrics"]["B"]["n_held"] for s in S]))
out["summary"] = summ
runs = [s for ds in out["datasets"] for s in ds["seeds"]]
out["counts"] = dict(
    runs=len(runs),
    B_above_floor_x=[min(s["metrics"]["B"]["E"] / s["metrics"]["floor"]["E"] for s in runs),
                     max(s["metrics"]["B"]["E"] / s["metrics"]["floor"]["E"] for s in runs)],
    C_below_B=sum(s["metrics"]["C"]["E"] < s["metrics"]["B"]["E"] for s in runs),
    C_hard_below_B=sum(s["metrics"]["C"]["hardening"] < s["metrics"]["B"]["hardening"] for s in runs),
    C_exc_above_B=sum(s["metrics"]["C"]["exceptions"] > s["metrics"]["B"]["exceptions"] for s in runs),
    C_malformed_below_B=sum(s["metrics"]["C"]["malformed"] < s["metrics"]["B"]["malformed"] for s in runs),
    auroc_C_minus_B=[min(s["metrics"]["C"]["auroc"] - s["metrics"]["B"]["auroc"] for s in runs),
                     max(s["metrics"]["C"]["auroc"] - s["metrics"]["B"]["auroc"] for s in runs)],
    auroc_B_minus_A=[min(s["metrics"]["B"]["auroc"] - s["metrics"]["A"]["auroc"] for s in runs),
                     max(s["metrics"]["B"]["auroc"] - s["metrics"]["A"]["auroc"] for s in runs)],
    repair_mean=float(np.mean([x["repair"] for x in summ])),
)
(HERE / "poster_data.json").write_text(json.dumps(out, indent=1))
for x in summ:
    print(f"{x['name']:15s} repair {x['repair']:.3f} {[round(v, 3) for v in x['repair_seeds']]}  held {x['repair_held']:.3f}  "
          f"E floor {x['E_floor']:.4f} B {x['E_B']:.4f} C {x['E_C']:.4f}  hard B {x['hardening_B']:.3f} C {x['hardening_C']:.3f}  "
          f"exc floor {x['exceptions_floor']:.2f} B {x['exceptions_B']:.2f} C {x['exceptions_C']:.2f}  "
          f"auc A {x['auroc_A']:.3f} B {x['auroc_B']:.3f} C {x['auroc_C']:.3f}  bad B {x['malformed_B']:.3f} C {x['malformed_C']:.3f}")
print(json.dumps(out["counts"], indent=1))
