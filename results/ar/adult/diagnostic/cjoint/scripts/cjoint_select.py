"""Select the C-joint tuning point with assoc.tune's own measure and select (rule fixed in 9c195fc)."""
import json, sys
from pathlib import Path
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn"); sys.path.insert(0, str(ROOT))
from assoc.cards import load_card
from assoc.data import read_table
from assoc.score import load_rule_sets
from assoc.vanilla import training_csv
from assoc.tune import measure_table, select

card = load_card("adult"); rs = load_rule_sets(card, 0)
it, vocab, rules = rs["itemizer"], rs["vocabulary"], rs["groups"]["target"]
train = read_table(training_csv(card, 0), card); oh_train = it.onehot(train, vocab)
prior = json.loads((ROOT / "results/ar/adult/phase2/tuning.json").read_text())
base_util = prior["selection"]["baseline_utility"]          # B's utility on the train rows, seed 0
T = ROOT / "runs/adult/diagnostic/Cjoint_tune_s0"
points = []
for ptag in ("p4000", "p12000"):
    for lrtag, lr in (("lr1e-05", 1e-5), ("lr3e-05", 3e-5)):
        for ep in (1, 3):
            d = T / ptag / f"{lrtag}_ep{ep}"
            pid = f"{ptag}_{lrtag}_ep{ep}"
            entry = {"id": pid, "point": {"learning_rate": lr, "epochs": ep, "batch_size": 16},
                     "pairs": int(ptag[1:])}
            st = d / "samples" / "sample_stats.json"
            if not (d / "samples" / "DONE").exists() or not st.exists():
                entry["status"] = "missing"; points.append(entry); continue
            stats = json.loads(st.read_text())
            fails = sum(stats["failures"].values())
            entry["parse_failure"] = fails / (fails + stats["valid_rows"])
            entry["short"] = bool(stats.get("short")) or stats["valid_rows"] < 10000
            tr = json.loads((d / "train.json").read_text())
            entry["train_loss"] = tr.get("train_loss")
            if entry["short"]:
                entry["measured"] = {"target_wMAE_training_side": float("nan"),
                                     "primary_utility_on_train_rows": float("nan")}
                entry["status"] = f"short ({stats['valid_rows']} rows)"
            else:
                entry["measured"] = measure_table(card, read_table(d / "samples" / "samples.csv", card),
                                                  train=train, oh_train=oh_train, rules=rules,
                                                  itemizer=it, vocabulary=vocab)
                entry["status"] = "ok"
            points.append(entry)
measured = [p for p in points if "measured" in p]
for p in measured:                       # a short point can never be selected
    if p["short"]:
        p["measured"]["target_wMAE_training_side"] = None
sel = select(measured, utility_guard=0.01, baseline_utility=base_util)
out = {"label": "ACTUAL, EXPLORATORY (C-joint tuning, seed 0)", "rule_commit": "9c195fc",
       "baseline_utility_B": base_util, "points": points, "selection": sel}
dest = ROOT / "results/ar/adult/diagnostic/cjoint/tuning.json"
dest.write_text(json.dumps(out, indent=2, default=str) + "\n")
def fmt(v, spec):
    return format(v, spec) if isinstance(v, (int, float)) and v == v else "-"
print(f"{'point':<24}{'status':<18}{'wMAE':>8}{'utility':>9}{'drop':>8}{'guard':>7}{'parse':>8}{'loss':>8}")
for p in points:
    m = p.get("measured", {})
    print(f"{p['id']:<24}{p['status']:<18}"
          f"{fmt(m.get('target_wMAE_training_side'), '.4f'):>8}"
          f"{fmt(m.get('primary_utility_on_train_rows'), '.4f'):>9}"
          f"{fmt(p.get('utility_drop_vs_B'), '+.4f'):>8}"
          f"{('yes' if p.get('passes_guard') else 'no'):>7}"
          f"{fmt(p.get('parse_failure'), '.4f'):>8}"
          f"{fmt(p.get('train_loss'), '.3f'):>8}")
print(f"\nB baseline utility {base_util:.4f}; reference: untuned C-joint p4000 lr1e-05 ep1 = 0.0856, B = 0.1353")
print("SELECTED:", sel["selected_id"], "wMAE", sel["selected_wMAE"])
print("written", dest)
