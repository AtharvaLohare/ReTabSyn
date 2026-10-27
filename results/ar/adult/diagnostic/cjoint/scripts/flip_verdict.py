"""Compare C-joint with its coin-flip control against the criterion committed in 4a7a192."""
import json, sys
from pathlib import Path
import pandas as pd
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn"); sys.path.insert(0, str(ROOT))
from assoc.cards import load_card
from assoc.score import load_rule_sets
from assoc.metrics import training_target_metrics
from assoc.vanilla import training_csv
card = load_card("adult"); D = ROOT/"runs/adult/diagnostic"; P = ROOT/"runs/adult/phase1/scores"
summ = json.loads((ROOT/"results/ar/adult/diagnostic/cjoint/summary.json").read_text())["seeds"]
THRESH = {"lr1e-05_ep1": 0.0180, "lr1e-05_ep3": 0.0179}
out = {"label": "ACTUAL, EXPLORATORY (C-joint coin-flip control)", "criterion_commit": "4a7a192", "seeds": {}}
imps = {t: [] for t in THRESH}
for s in (0, 1, 2):
    rs = load_rule_sets(card, s); it, v, rules = rs["itemizer"], rs["vocabulary"], rs["groups"]["target"]
    oh_tr = it.onehot(pd.read_csv(training_csv(card, s)), v)
    tr = lambda p: training_target_metrics(it.onehot(pd.read_csv(p), v), oh_tr, rules)["wMAE"]
    B_tr = summ[str(s)]["B_training_side"]; row = {"B_training_side": B_tr}
    for t in THRESH:
        f = D/f"Cjoint_flip_s{s}/{t}"
        sm = json.loads((f/"score/summary.json").read_text())
        flip_tr = tr(f/"samples/samples.csv")
        cj = summ[str(s)]["tables"][f"Cjoint_{t}"]
        row[t] = {"flip_training_side": flip_tr, "flip_improvement": B_tr - flip_tr,
                  "cjoint_training_side": cj["training_side_wMAE"], "cjoint_improvement": B_tr - cj["training_side_wMAE"],
                  "flip_target_wMAE": sm["target_wMAE"], "flip_heldout_wMAE": sm["heldout_wMAE"],
                  "cjoint_target_wMAE": cj["target_wMAE"], "cjoint_heldout_wMAE": cj["heldout_wMAE"],
                  "B_target_wMAE": summ[str(s)]["tables"]["B"]["target_wMAE"],
                  "B_heldout_wMAE": summ[str(s)]["tables"]["B"]["heldout_wMAE"]}
        imps[t].append(B_tr - flip_tr)
    out["seeds"][str(s)] = row
out["verdict"] = {}
for t, th in THRESH.items():
    m = sum(imps[t]) / 3
    out["verdict"][t] = {"control_mean_improvement": m, "threshold": th, "calibration_does_the_work": m < th}
dest = ROOT/"results/ar/adult/diagnostic/cjoint/coinflip_control.json"
dest.write_text(json.dumps(out, indent=2) + "\n")
print(f"{'seed':<5}{'point':<13}{'B':>8}{'C-joint':>9}{'coin-flip':>10}   test target B/Cj/flip     test held-out B/Cj/flip")
for s, row in out["seeds"].items():
    for t in THRESH:
        r = row[t]
        print(f"{s:<5}{t:<13}{row['B_training_side']:>8.4f}{r['cjoint_training_side']:>9.4f}{r['flip_training_side']:>10.4f}"
              f"   {r['B_target_wMAE']:.4f}/{r['cjoint_target_wMAE']:.4f}/{r['flip_target_wMAE']:.4f}"
              f"   {r['B_heldout_wMAE']:.4f}/{r['cjoint_heldout_wMAE']:.4f}/{r['flip_heldout_wMAE']:.4f}")
for t, v in out["verdict"].items():
    print(f"VERDICT {t}: control mean improvement {v['control_mean_improvement']:+.4f} vs threshold {v['threshold']:.4f}"
          f" -> calibration does the work: {v['calibration_does_the_work']}")
print("written", dest)
