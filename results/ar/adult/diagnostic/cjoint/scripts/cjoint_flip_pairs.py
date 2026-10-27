"""Coin-flip control for C-joint: C-joint's exact pairs, preferred row chosen by a fair coin.

Same two rows and same strength q per pair; only the direction is randomised,
so the pairs carry no calibration information. EXPLORATORY control.
"""
import json, sys, random
from pathlib import Path
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn")
seed = int(sys.argv[1])
src = ROOT / f"runs/adult/diagnostic/Cjoint_s{seed}/pairs.jsonl"
out = ROOT / f"runs/adult/diagnostic/Cjoint_flip_s{seed}"
out.mkdir(parents=True, exist_ok=True)
rng = random.Random(1000 + seed)
pairs, flipped = [], 0
for line in open(src):
    p = json.loads(line)
    if rng.random() < 0.5:
        p["chosen"], p["rejected"] = p["rejected"], p["chosen"]
        flipped += 1
    p["rule_item"] = "row-coinflip"
    pairs.append(p)
with open(out / "pairs.jsonl", "w") as f:
    for p in pairs: f.write(json.dumps(p) + "\n")
q = [p["pref_prob"] for p in pairs]
stats = {"label": "EXPLORATORY (C-joint coin-flip control pairs)", "source": str(src.relative_to(ROOT)),
         "n_pairs": len(pairs), "n_flipped": flipped, "q_mean": sum(q) / len(q), "coin_seed": 1000 + seed}
(out / "pair_stats.json").write_text(json.dumps(stats, indent=2) + "\n")
print(f"seed {seed}: {len(pairs)} pairs, {flipped} flipped ({flipped/len(pairs):.1%}), q_mean {stats['q_mean']:.4f}")
