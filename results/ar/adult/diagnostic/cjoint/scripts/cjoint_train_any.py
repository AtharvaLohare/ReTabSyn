"""Train C-joint from B on the whole-row pairs (EXPLORATORY). Reuses C's trainer unchanged."""
import json, sys
from pathlib import Path
ROOT = Path("/u/student/2023/es23btech11010/ReTabSyn")
sys.path.insert(0, str(ROOT))
from assoc.calibrate import train_pairs
from assoc.runs import seed_all

lr, ep, tag = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
base = ROOT / f"runs/adult/diagnostic/{sys.argv[5]}_s{seed}"
pairs = [json.loads(l) for l in open(base / "pairs.jsonl")]
seed_all(seed)
out = base / tag / "model"
out.mkdir(parents=True, exist_ok=True)
res = train_pairs(pairs, model_dir=ROOT / f"runs/adult/phase1/s{seed}/B/model", output_dir=out,
                  learning_rate=lr, epochs=ep, batch_size=16, beta=1.0, lambda_reg=0.1, seed=seed)
res["label"] = "EXPLORATORY (C-joint training, GPU)"
(base / tag / "train.json").write_text(json.dumps(res, indent=2, default=str) + "\n")
print(f"[cjoint] {tag}: loss {res['loss_first']} -> {res['loss_last']}, train_loss {res['train_loss']}, "
      f"non-finite {res['non_finite_losses']}, pairs {res['n_pairs']}")
