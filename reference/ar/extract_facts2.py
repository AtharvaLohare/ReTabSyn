import sys, types, math, numpy as np, pandas as pd
import assoc_audit as aa
for name in ["torch","torch.nn","torch.nn.functional","trl","trl.trainer","trl.trainer.dpo_trainer","DPOUtils"]:
    sys.modules[name] = types.ModuleType(name)
sys.modules["torch"].Tensor = type("Tensor", (), {}); sys.modules["torch"].nn = sys.modules["torch.nn"]
sys.modules["torch.nn"].functional = sys.modules["torch.nn.functional"]
sys.modules["trl.trainer.dpo_trainer"].PreferenceCollator = type("PreferenceCollator", (), {})
sys.modules["DPOUtils"].DPOPositiveTrainer = type("DPOPositiveTrainer", (), {})
import retabsyn_calibration as rc

df = aa.load_adult("data/adult-all.csv")
train, mine, val, test = aa.make_splits(df, n_train=1000, seed=0)
rs = aa.build_rule_sets(train, mine, val, aa.ADULT_NUMERIC, aa.ADULT_LABEL, seed=0)
itz = rs["itemizer"]; oh_te = itz.onehot(test, rs["vocab"])
print("HARD rules: train conf vs TEST conf")
for r in rs["hard"]:
    nA, nAB, _, _ = aa._counts(oh_te, r.lhs, r.rhs)
    print(f"   {r.name():80s} train={r.stats['target']:.3f} (nA={r.stats['nA_train']}) test={nAB/nA:.4f}")

rule = [r for r in rs["target"] if r.lhs == ("marital-status=Married-civ-spouse",) and r.rhs == "sex=Male"][0]
def lam(t, s): return math.log(t/(1-t)) - math.log(s/(1-s))
for tgt in (0.888, rule.stats["target"]):
    for cur in (0.98, 0.80):
        l = lam(tgt, cur)
        P = pd.DataFrame(rc.build_calibration_pairs(train, itz, rs["vocab"], [rule], [l], beta=1.0, seed=0))
        e = P.iloc[0]
        print(f"\ntarget={tgt:.4f} current={cur}: lambda={l:+.4f} -> {len(P)} pairs, q={e.pref_prob:.4f}")
        print("   PROMPT  :", e.prompt)
        print("   CHOSEN  :", repr(e.chosen), "| REJECTED:", repr(e.rejected))
        print("   chosen values:", P.chosen.value_counts().to_dict(), "| rejected values:", P.rejected.value_counts().to_dict())

# stand-in generator structure
gen = aa.TinyARGenerator().fit(itz.item_frame(train))
print("\nSTAND-IN column order + parents:")
for c in gen.cols: print(f"   {c:15s} <- {gen.parents[c]}  ({len(gen.levels[c])} levels)")
eff = pd.read_csv("audit_out/filter_efficiency.csv"); print("\nfilter efficiency per sampling seed:\n", eff.round(4).to_string())
m = pd.read_csv("audit_out/calibration_metrics.csv")
print("\nrows of calibration_metrics.csv:", len(m), "| methods:", m.method.unique().tolist())
print(m[m.rules=="target"].groupby("method")[["n_rules","wMAE","exaggeration","exception_retention","hardening_rate"]].agg(["mean","std"]).round(4).to_string())
