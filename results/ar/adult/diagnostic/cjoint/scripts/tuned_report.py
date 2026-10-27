"""Tuned C-joint (12000 pairs, lr 3e-5, 1 epoch) on all three seeds, against the unchanged bar."""
import json, sys
from pathlib import Path
import pandas as pd
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn"); sys.path.insert(0, str(ROOT))
from assoc.cards import load_card
from assoc.score import load_rule_sets
from assoc.metrics import training_target_metrics
from assoc.vanilla import training_csv
card = load_card("adult")
summ = json.loads((ROOT/"results/ar/adult/diagnostic/cjoint/summary.json").read_text())["seeds"]
out = {"label": "ACTUAL, EXPLORATORY (tuned C-joint, fresh runs; seed 0 chose the point)",
       "point": {"pairs": 12000, "learning_rate": 3e-5, "epochs": 1}, "seeds": {}}
def gap(t, m, x): return (t["B"][m] - x) / (t["B"][m] - t["floor"][m])
def kept(t, u): return (u - t["A"]["primary_utility"]) / (t["B"]["primary_utility"] - t["A"]["primary_utility"])
rows = []
for s in ("0", "1", "2"):
    d = ROOT/f"runs/adult/diagnostic/Cjoint_tuned_s{s}/p12000/lr3e-05_ep1"
    sm = json.loads((d/"score/summary.json").read_text())
    u = sm.get("primary_utility")
    if u is None: u = json.loads((d/"score/score.json").read_text())["utility"]["primary"]
    rs = load_rule_sets(card, int(s)); it, v, rules = rs["itemizer"], rs["vocabulary"], rs["groups"]["target"]
    oh_tr = it.onehot(pd.read_csv(training_csv(card, int(s))), v)
    tr = training_target_metrics(it.onehot(pd.read_csv(d/"samples/samples.csv"), v), oh_tr, rules)["wMAE"]
    st = json.loads((d/"samples/sample_stats.json").read_text()); f = sum(st["failures"].values())
    pf = f / (f + st["valid_rows"])
    T = summ[s]["tables"]; un = T["Cjoint_lr1e-05_ep1"]
    r = {"target_wMAE": sm["target_wMAE"], "heldout_wMAE": sm["heldout_wMAE"], "utility": u,
         "training_side_wMAE": tr, "parse_failure": pf, "bar": summ[s]["bar_training_side"],
         "target_gap_closed": gap(T, "target_wMAE", sm["target_wMAE"]),
         "heldout_gap_closed": gap(T, "heldout_wMAE", sm["heldout_wMAE"]),
         "utility_gain_kept": kept(T, u),
         "untuned": {"target_gap_closed": gap(T, "target_wMAE", un["target_wMAE"]),
                     "heldout_gap_closed": gap(T, "heldout_wMAE", un["heldout_wMAE"]),
                     "utility_gain_kept": kept(T, un["primary_utility"])},
         "D3": {"target_gap_closed": gap(T, "target_wMAE", T["D3"]["target_wMAE"]),
                "heldout_gap_closed": gap(T, "heldout_wMAE", T["D3"]["heldout_wMAE"]),
                "utility_gain_kept": kept(T, T["D3"]["primary_utility"])}}
    r["pass"] = {"training_side_below_bar": tr < r["bar"], "heldout_below_B": sm["heldout_wMAE"] < T["B"]["heldout_wMAE"],
                 "parse_below_B": pf < summ[s]["B_parse_failure"]}
    r["pass"]["all"] = all(r["pass"].values())
    out["seeds"][s] = r; rows.append((s, r, T))
print(f"{'seed':<5}{'B tgt':>7}{'tuned':>7}{'B held':>8}{'tuned':>7}{'util B':>8}{'tuned':>7}{'tr-side':>8}{'bar':>7}{'parse':>7}  pass")
for s, r, T in rows:
    print(f"{s:<5}{T['B']['target_wMAE']:>7.4f}{r['target_wMAE']:>7.4f}{T['B']['heldout_wMAE']:>8.4f}{r['heldout_wMAE']:>7.4f}"
          f"{T['B']['primary_utility']:>8.4f}{r['utility']:>7.4f}{r['training_side_wMAE']:>8.4f}{r['bar']:>7.4f}{r['parse_failure']:>7.4f}  {r['pass']['all']}")
print("\nshare of gap closed / utility gain kept, mean over seeds:")
for name, key in [("tuned C-joint", None), ("untuned C-joint", "untuned"), ("D3", "D3")]:
    g = lambda k: sum((r[k] if key is None else r[key][k]) for _, r, _ in rows) / 3
    per = lambda k: " / ".join(f"{(r[k] if key is None else r[key][k]):.0%}" for _, r, _ in rows)
    print(f"  {name:<16} target {g('target_gap_closed'):>4.0%} ({per('target_gap_closed')})   held-out {g('heldout_gap_closed'):>4.0%} ({per('heldout_gap_closed')})   utility kept {g('utility_gain_kept'):>4.0%} ({per('utility_gain_kept')})")
dest = ROOT/"results/ar/adult/diagnostic/cjoint/tuned_summary.json"
dest.write_text(json.dumps(out, indent=2) + "\n"); print("written", dest)
