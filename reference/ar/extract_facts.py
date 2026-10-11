import json, math, numpy as np, pandas as pd
from scipy.stats import fisher_exact
import assoc_audit as aa

raw = pd.read_csv("data/adult-all.csv", header=None, names=aa.ADULT_COLUMNS, skipinitialspace=True, na_values=["?"])
df = aa.load_adult("data/adult-all.csv")
train, mine, val, test = aa.make_splits(df, n_train=1000, seed=0)
print("RAW rows", len(raw), "| after dropna", len(df), "| test", len(test), "| train pool", len(df)-len(test),
      "| train", len(train), "| mine", len(mine), "| val", len(val))
print("overlap train/test indices:", len(set(map(tuple, train.values.tolist())) & set(map(tuple, test.values.tolist()))), "(identical-content rows, not index overlap)")
rs = aa.build_rule_sets(train, mine, val, aa.ADULT_NUMERIC, aa.ADULT_LABEL, seed=0)
itz = rs["itemizer"]
print("\nITEMIZER columns:", itz.cols)
for c, s in itz.spec.items():
    share = (train[c] == s["mode"]).mean() if s["mode"] is not None else None
    print(f"  {c}: mode={s['mode']} share={share} inner_edges={list(np.round(s['inner'],3))} labels={s['labels']}")
print("vocab size (items seen in 1000 rows):", len(rs["vocab"]))

# example row -> transaction
ex = train[(train["marital-status"]=="Married-civ-spouse") & (train.sex=="Male")].iloc[0]
print("\nEXAMPLE ROW:", ex.to_dict())
print("TRANSACTION:", itz.item_frame(ex.to_frame().T).iloc[0].tolist())

print("\nCOUNTS: candidates", rs["n_candidates"], "| validated", len(rs["validated"]), "| hard", len(rs["hard"]),
      "| soft", len(rs["soft_all"]), "| soft after pruning", len(rs["soft"]), "| target", len(rs["target"]),
      "| held-out", len(rs["heldout"]), "| forbidden", len(rs["forbidden"]))
t_all = np.array([r.stats["target"] for r in rs["soft_all"]])
print("soft pooled confidence: min %.3f max %.3f; #<0.5 = %d; #<0.6 = %d" % (t_all.min(), t_all.max(), (t_all<0.5).sum(), (t_all<0.6).sum()))
print("LHS sizes among soft (pruned):", pd.Series([len(r.lhs) for r in rs["soft"]]).value_counts().to_dict())
print("label in LHS (pruned soft):", sum(any(i.startswith("income=") for i in r.lhs) for r in rs["soft"]))
tc = sorted({aa.item_column(r.rhs) for r in rs["target"]}); hc = sorted({aa.item_column(r.rhs) for r in rs["heldout"]})
print("TARGET consequent columns:", tc); print("HELD-OUT consequent columns:", hc)
print("\nHARD rules:"); [print("  ", r.name(), round(r.stats["target"],3)) for r in rs["hard"]]
oh_te = itz.onehot(test, rs["vocab"])
print("\nFORBIDDEN pairs (E_mine, E_val, p, real test rate):")
for p in rs["forbidden"]:
    a,b = p["pair"]; print(f"   {a} & {b}: E_mine={p['E_mine']:.1f} E_val={p['E_val']:.1f} p={p['p']:.2e} test_rate={(oh_te[a]&oh_te[b]).mean():.4%}")

# the Married -> Male rule
key = ("marital-status=Married-civ-spouse",); rhs = "sex=Male"
hit = [r for r in rs["validated"] if r.lhs == key and r.rhs == rhs]
grp = "target" if any(r.lhs==key and r.rhs==rhs for r in rs["target"]) else ("held-out" if any(r.lhs==key and r.rhs==rhs for r in rs["heldout"]) else "pruned/not soft")
print("\nRULE Married->Male validated:", bool(hit), "| group:", grp)
for name, d in [("mine", mine), ("val", val), ("train(1000)", train), ("test", test)]:
    oh = itz.onehot(d, rs["vocab"]); nA, nAB, nB, n = aa._counts(oh, key, rhs)
    p = fisher_exact([[nAB, nA-nAB],[nB-nAB, n-nA-nB+nAB]], alternative="greater")[1]
    print(f"   {name}: n={n} nA={nA} nAB={nAB} conf={nAB/nA:.4f} suppA={nA/n:.4f} supp(A,b)={nAB/n:.4f} base(b)={nB/n:.4f} lift={(nAB/nA)/(nB/n):.3f} fisher_p={p:.2e}")
if hit: print("   stats:", {k:(round(v,6) if isinstance(v,float) else v) for k,v in hit[0].stats.items()})
json.dump(dict(target_cols=tc, heldout_cols=hc), open("audit_out/split_cols.json","w"))
