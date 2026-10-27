"""Split each table's target-rule error into 'mix' and 'within' with the project's own lever check.

Decided in advance (commit 4a7a192): if C-joint works by repairing the composition, its mix
error should shrink far more than its within error, relative to B. Z is found on the 1,000
training rows only, so the same Z is used for every table; the test split is not read.
"""
import json, sys
from pathlib import Path
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn"); sys.path.insert(0, str(ROOT))
from assoc.cards import load_card
from assoc.config import load_phase2_config
from assoc.data import read_table
from assoc.score import load_rule_sets
from assoc.vanilla import training_csv
from assoc.lever_check import lever_check

card = load_card("adult"); cfg = load_phase2_config()["lever_check"]
TABLES = {"A": "runs/adult/phase1/s{s}/samples/A_model/samples.csv",
          "B": "runs/adult/phase1/s{s}/samples/B_model/samples.csv",
          "C": "runs/adult/phase2/s{s}/C/samples/model/samples.csv",
          "D3": "runs/adult/phase2/s{s}/D3/samples.csv",
          "C-joint 1ep": "runs/adult/diagnostic/Cjoint_s{s}/lr1e-05_ep1/samples/samples.csv",
          "C-joint 3ep": "runs/adult/diagnostic/Cjoint_s{s}/lr1e-05_ep3/samples/samples.csv"}
out = {"label": "ACTUAL, EXPLORATORY (lever-check decomposition per table)", "seeds": {}}
for s in (0, 1, 2):
    rs = load_rule_sets(card, s); train = read_table(training_csv(card, s), card)
    seed = {}
    for name, pat in TABLES.items():
        res = lever_check(train, read_table(ROOT / pat.format(s=s), card), rs, settings=cfg)
        mix = within = noz = 0.0
        for r in res["per_rule"]:
            w = float(r.get("weight_train") or 0.0)
            if r.get("Z") and r.get("mix") is not None:
                mix += w * abs(r["mix"]); within += w * abs(r["within"])
            elif r.get("gap") is not None:
                noz += w * abs(r["gap"])
        seed[name] = {"mix": mix, "within": within, "no_Z": noz}
    out["seeds"][str(s)] = seed
    print(f"\n=== seed {s} ===   weighted |error|, rules with a Z split into mix / within; other rules as no-Z")
    print(f"{'table':<14}{'mix':>9}{'within':>9}{'no-Z':>9}     mix vs B   within vs B")
    b = seed["B"]
    for name, v in seed.items():
        print(f"{name:<14}{v['mix']:>9.4f}{v['within']:>9.4f}{v['no_Z']:>9.4f}"
              f"     {v['mix']/b['mix']:>7.0%}     {v['within']/b['within']:>7.0%}")
dest = ROOT / "results/ar/adult/diagnostic/cjoint/mix_check.json"
dest.write_text(json.dumps(out, indent=2) + "\n"); print("\nwritten", dest)
