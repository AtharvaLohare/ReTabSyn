"""Compute the real-data utility ceiling for each dataset.

Synthetic-data utility is measured train-on-synthetic / test-on-real (TSTR).
That number is uninterpretable alone: 0.61 F1 is excellent if a model trained
on the REAL training split scores 0.65, and poor if it scores 0.90. This
computes that ceiling -- train on real, test on the same real held-out split,
same classifier -- so every TSTR figure can be read as a fraction of what is
achievable.

The ceiling depends only on the dataset, not on the model or temperature, so it
is computed once per dataset and cached to runs/real_baselines.json.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dataset_utils import load_dataset_config, load_split  # noqa: E402
from DPOUtils import train_and_predict        # noqa: E402

DATASETS = {
    "adult": "datasets/adult/data/adult_2k.csv",
    "university": "datasets/university/data/university.csv",
    "business_licenses": "datasets/business_licenses/data/business_licenses_20k.csv",
}

out_path = "runs/real_baselines.json"
results = json.load(open(out_path)) if os.path.exists(out_path) else {}

for name, path in DATASETS.items():
    if name in results:
        print(f"{name}: cached, skipping")
        continue
    train, test = load_split(path)
    target = train.columns[-1]
    print(f"\n=== {name} — target '{target}', train {len(train)} real, test {len(test)} real ===")
    t0 = time.time()
    try:
        _, _, _, m = train_and_predict(train, target, model_type="xgboost",
                                       test_df=test, return_metrics=True,
                                       task=load_dataset_config(name).get("task"))
        m["seconds"] = round(time.time() - t0, 1)
        m["target"] = target
        results[name] = m
        print(f"{name}: {m}")
    except Exception as e:
        print(f"{name}: FAILED — {e}")
        results[name] = {"error": str(e), "target": target}
    os.makedirs("runs", exist_ok=True)
    json.dump(results, open(out_path, "w"), indent=2)
    print(f"wrote {out_path}")

print("\n=== REAL -> REAL CEILINGS ===")
for name, m in results.items():
    if "error" in m:
        print(f"  {name:<20} FAILED: {m['error'][:60]}")
    elif m.get("task") == "regression":
        print(f"  {name:<20} RMSE {m['rmse']:.3f}   ({m['seconds']}s)")
    else:
        print(f"  {name:<20} F1 {m['f1']:.4f}  AUROC {m['auroc']:.4f}   ({m['seconds']}s)")
