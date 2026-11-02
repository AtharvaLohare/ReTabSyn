"""What-if, real rows only (no model, test split never used):
rules and floor at N=1000 vs N=6000. Truth = the pool rows not drawn."""
import json, sys
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
sys.path.insert(0, "/u/student/2023/es23btech11010/ReTabSyn")
from assoc.cards import load_card
from assoc.data import clean_frame, pool_and_test
from assoc.config import load_rules_config
from assoc.rules import build_rule_sets, gate1, wilson
from assoc.metrics import confidences, calibration_metrics

out = []
for name in sys.argv[1:]:
    card = load_card(name)
    cfg = load_rules_config(None)
    clean, _ = clean_frame(card)
    pool, test = pool_and_test(clean, card)
    del test                                   # never used
    for n in (1000, 6000):
        for s in (0, 1, 2):
            tr = pool.sample(n=n, random_state=s)
            rest = pool.drop(index=tr.index)
            tr = tr.reset_index(drop=True)
            mi, va = train_test_split(tr, test_size=0.5, random_state=s)
            rs = build_rule_sets(tr, mi.reset_index(drop=True), va.reset_index(drop=True),
                                 numeric_cols=card.numeric, target_column=card.target,
                                 exclude=card.transaction_exclude, settings=cfg, seed=s)
            itz, vocab = rs["itemizer"], rs["vocab"]
            oh_tr, oh_rest = itz.onehot(tr, vocab), itz.onehot(rest, vocab)
            row = dict(dataset=name, N=n, seed=s, truth_rows=len(rest),
                       candidates=rs["n_candidates"], validated=len(rs["validated"]),
                       hard=len(rs["hard"]), soft=len(rs["soft_all"]), soft_dedup=len(rs["soft"]),
                       target=len(rs["target"]), heldout=len(rs["heldout"]),
                       gate1=gate1(rs, **cfg["gate1"])["count"])
            for g in ("target", "heldout"):
                rules = rs[g]
                m = calibration_metrics(confidences(oh_rest, rules), confidences(oh_tr, rules),
                                        **cfg["metrics"])
                row[f"floor_{g}_wMAE"] = round(m["wMAE"], 4)
                row[f"floor_{g}_exag"] = round(m["exaggeration"], 4)
                widths = []
                for r in rules:
                    nA = int(oh_tr[list(r.lhs)].all(axis=1).sum())
                    nAB = int((oh_tr[list(r.lhs)].all(axis=1) & oh_tr[r.rhs]).sum())
                    lo, hi = wilson(nAB, nA); widths.append(hi - lo)
                row[f"{g}_wilson_width_median"] = round(float(np.median(widths)), 4) if widths else None
            out.append(row); print(json.dumps(row), flush=True)
json.dump(out, open(sys.argv[0].replace(".py", f"_{'_'.join(sys.argv[1:])}.json"), "w"), indent=1)
