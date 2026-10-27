"""Tuned C-joint vs its coin-flip control, against the threshold committed in 65c63b0 (0.0269)."""
import json, sys
from pathlib import Path
import pandas as pd
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn"); sys.path.insert(0, str(ROOT))
from assoc.cards import load_card
from assoc.score import load_rule_sets
from assoc.metrics import training_target_metrics
from assoc.vanilla import training_csv
card = load_card("adult"); THRESH = 0.0269
S = json.loads((ROOT/"results/ar/adult/diagnostic/cjoint/summary.json").read_text())["seeds"]
T = json.loads((ROOT/"results/ar/adult/diagnostic/cjoint/tuned_summary.json").read_text())["seeds"]
out = {"label": "ACTUAL, EXPLORATORY (tuned C-joint coin-flip control)", "threshold": THRESH,
       "criterion_commit": "65c63b0", "seeds": {}}
imps = []
print(f"{'seed':<6}{'B tr':>8}{'tuned':>8}{'flip':>8}   test target B/tuned/flip     test held-out B/tuned/flip")
for s in "012":
    d = ROOT/f"runs/adult/diagnostic/Cjoint_tunedflip_s{s}/p12000/lr3e-05_ep1"
    rs = load_rule_sets(card, int(s)); it, v, rules = rs["itemizer"], rs["vocabulary"], rs["groups"]["target"]
    oh_tr = it.onehot(pd.read_csv(training_csv(card, int(s))), v)
    flip_tr = training_target_metrics(it.onehot(pd.read_csv(d/"samples/samples.csv"), v), oh_tr, rules)["wMAE"]
    sm = json.loads((d/"score/summary.json").read_text())
    B = S[s]["tables"]["B"]; b_tr = S[s]["B_training_side"]; t = T[s]
    imps.append(b_tr - flip_tr)
    out["seeds"][s] = {"B_training_side": b_tr, "tuned_training_side": t["training_side_wMAE"],
                       "flip_training_side": flip_tr, "flip_target_wMAE": sm["target_wMAE"],
                       "flip_heldout_wMAE": sm["heldout_wMAE"]}
    print(f"s{s:<5}{b_tr:>8.4f}{t['training_side_wMAE']:>8.4f}{flip_tr:>8.4f}"
          f"   {B['target_wMAE']:.4f}/{t['target_wMAE']:.4f}/{sm['target_wMAE']:.4f}"
          f"   {B['heldout_wMAE']:.4f}/{t['heldout_wMAE']:.4f}/{sm['heldout_wMAE']:.4f}")
m = sum(imps) / 3
out["control_mean_improvement"] = m; out["calibration_does_the_work"] = m < THRESH
print(f"\nVERDICT: control mean improvement {m:+.4f} vs threshold {THRESH} -> calibration does the work: {m < THRESH}")
dest = ROOT/"results/ar/adult/diagnostic/cjoint/tuned_coinflip_control.json"
dest.write_text(json.dumps(out, indent=2) + "\n"); print("written", dest)
