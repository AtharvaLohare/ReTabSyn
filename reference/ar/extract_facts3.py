import numpy as np, pandas as pd, math
from scipy.optimize import brentq
import assoc_audit as aa
from toy_dpo_9010 import run, sig, logit

# ---- (1) how many TARGET rules have a consequent that another single column nearly determines inside the region?
df = aa.load_adult("data/adult-all.csv")
train, mine, val, test = aa.make_splits(df, n_train=1000, seed=0)
rs = aa.build_rule_sets(train, mine, val, aa.ADULT_NUMERIC, aa.ADULT_LABEL, seed=0)
itz = rs["itemizer"]; items = itz.item_frame(train); oh = itz.onehot(train, rs["vocab"])
rows = []
for r in rs["target"]:
    a = np.ones(len(train), bool)
    for it in r.lhs: a &= oh[it].to_numpy()
    b = oh[r.rhs].to_numpy(); bcol = aa.item_column(r.rhs)
    best = (0.0, None)
    for c in itz.cols:
        if c == bcol or c in {aa.item_column(i) for i in r.lhs}: continue
        sub = pd.DataFrame({"v": items[c].to_numpy()[a], "b": b[a]})
        g = sub.groupby("v")["b"].agg(["mean", "size"])
        det = g[(g["size"] >= 5) & ((g["mean"] >= 0.95) | (g["mean"] <= 0.05))]["size"].sum() / a.sum()
        if det > best[0]: best = (det, c)
    rows.append(dict(rule=r.name(), rhs_col=bcol, determined_share=best[0], by=best[1]))
R = pd.DataFrame(rows)
print("TARGET rules:", len(R), "| by consequent column:", R.rhs_col.value_counts().to_dict())
for th in (0.5, 0.8, 0.9):
    print(f"  rules where one other column fixes the consequent for >= {th:.0%} of region rows: {(R.determined_share>=th).sum()}")
print("  by consequent column (share of rules with determined_share>=0.8):", R.assign(d=R.determined_share>=0.8).groupby("rhs_col")["d"].mean().round(2).to_dict())
print(R[R.rule.str.contains("Married-civ-spouse} -> {sex=Male")].to_string(index=False))

# ---- (2) toy: final log-odds, guard trips, and closed-form fixed points
def dpop_fixed_point(p_ref, beta, lam=0.1, w=(0.9, 0.1)):
    u_ref = logit(p_ref)
    def g(u):
        d = u - u_ref
        return -w[0]*beta*sig(-beta*d) + w[1]*beta*sig(beta*d) + w[1]*lam*sig(u)*(u > u_ref)
    return sig(brentq(g, u_ref, u_ref + 200))
print("\nTOY runs (lr=0.5, up to 200,000 full-batch steps, stop if |u|>60):")
cases = []
for p_ref in (0.70, 0.90):
    for beta in (0.1, 1.0):
        pf, tr = run(p_ref, [(0.9, "b", 1.0), (0.1, "bp", 1.0)], beta=beta)
        pure = sig(logit(p_ref) + logit(0.9) / beta)
        cases.append(("90/10 hard pairs", p_ref, beta, pf, tr.get("diverged_at"), pure, dpop_fixed_point(p_ref, beta)))
pf, tr = run(0.70, [(1.0, "b", 1.0)], beta=0.1)
cases.append(("100% one-directional", 0.70, 0.1, pf, tr.get("diverged_at"), 1.0, 1.0))
for p_ref in (0.70, 0.90, 0.99):
    for beta in (0.1, 1.0):
        lt = logit(0.9) - logit(p_ref); q = sig(beta * abs(lt))
        pf, tr = run(p_ref, [(1.0, "b" if lt >= 0 else "bp", q)], beta=beta)
        cases.append((f"residual soft label q={q:.4f}", p_ref, beta, pf, tr.get("diverged_at"), 0.9, 0.9))
for c in cases:
    print(f"  {c[0]:30s} p_ref={c[1]:.2f} beta={c[2]:.1f} final={c[3]:.6f} guard_trip_step={c[4]} pureDPO_pred={c[5]:.6f} DPO+DPOP_pred={c[6]:.6f}")
