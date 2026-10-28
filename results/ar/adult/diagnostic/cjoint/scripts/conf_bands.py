"""Post-hoc subset view (NOT a protocol change): target-rule error split by the rule's confidence.

Uses each score file's saved per-rule table (test-split truth, test weight, table confidence),
so nothing is re-scored. Confidence band = the rule's frozen 1,000-row target t_k.
"""
import json
from pathlib import Path
R = Path("/u/student/2023/es23btech11010/ReTabSyn/runs/adult")
TABLES = {"floor": "phase1/scores/floor_and_real_s{s}", "A": "phase1/scores/A_model_s{s}",
          "B": "phase1/scores/B_model_s{s}", "C": "phase1/scores/C_model_s{s}", "D3": "phase1/scores/D3_s{s}",
          "C-joint": "diagnostic/Cjoint_s{s}/lr1e-05_ep1/score",
          "C-joint tuned": "diagnostic/Cjoint_tuned_s{s}/p12000/lr3e-05_ep1/score"}
def wmae(rules):
    num = sum(r["test"]["w"] * abs(r["table"]["conf"] - r["test"]["conf"]) for r in rules)
    den = sum(r["test"]["w"] for r in rules)
    return num / den if den else float("nan")
for s in (0, 1, 2):
    print(f"\n=== seed {s} ===")
    res = {}
    for name, pat in TABLES.items():
        d = R / pat.format(s=s)
        j = json.loads((d / "score.json").read_text())
        rules = [r for r in j["per_rule"]["target"]
                 if r.get("table") and r["table"].get("conf") is not None and r["test"].get("conf") is not None]
        full_reported = j["association"]["target"]["wMAE"]
        hi = [r for r in rules if r["target_train"] >= 0.8]; lo = [r for r in rules if r["target_train"] < 0.8]
        res[name] = (wmae(rules), full_reported, wmae(hi), len(hi), wmae(lo), len(lo))
    print(f"{'table':<15}{'all (check)':>18}{'conf>=0.8':>12}{'n':>4}{'conf<0.8':>11}{'n':>4}")
    for name, (a, rep, h, nh, l, nl) in res.items():
        print(f"{name:<15}{a:>8.4f} ({rep:.4f}){h:>12.4f}{nh:>4}{l:>11.4f}{nl:>4}")
    fl, B = res["floor"], res["B"]
    print("  share of B's gap to the floor closed, conf>=0.8 / conf<0.8:")
    for name in ("C", "D3", "C-joint", "C-joint tuned"):
        x = res[name]
        print(f"    {name:<14}{(B[2]-x[2])/(B[2]-fl[2]):>7.0%} / {(B[4]-x[4])/(B[4]-fl[4]):>5.0%}")
