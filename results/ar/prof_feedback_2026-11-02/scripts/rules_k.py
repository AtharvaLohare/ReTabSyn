"""Training side only (no test split): (a) are our rules from closed itemsets on the
mining half; (b) raking B's 30,000-row pool on top-K target rules vs all of them."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/u/student/2023/es23btech11010/ReTabSyn")
from assoc.cards import load_card
from assoc.data import read_table
from assoc.score import load_rule_sets
from assoc.posthoc import read_pool
from assoc.rules import region_mask
from assoc.baselines import rake
from assoc.metrics import ess_fraction

R = "/u/student/2023/es23btech11010/ReTabSyn/runs"
res = []
for name in sys.argv[1:]:
    card = load_card(name)
    for s in (0, 1, 2):
        rs = load_rule_sets(card, s)
        itz, vocab = rs["itemizer"], rs["vocabulary"]
        tr = read_table(f"{R}/{name}/data/s{s}/{name}_n1000_s{s}.csv", card)
        mi = tr.iloc[json.load(open(f"{R}/{name}/data/s{s}/mine_idx.json"))].reset_index(drop=True)
        oh_mi = itz.onehot(mi, vocab).astype(bool)
        allr = [r for g in ("target", "heldout", "hard") for r in rs["groups"][g]]
        def closed(items):
            m = oh_mi[list(items)].all(axis=1).to_numpy()
            if m.sum() == 0: return True
            others = [c for c in oh_mi.columns if c not in items]
            return not oh_mi.loc[m, others].all(axis=0).any()
        n_closed_x = sum(closed(list(r.lhs) + [r.rhs]) for r in allr)
        n_closed_lhs = sum(closed(list(r.lhs)) for r in allr)
        tgt = rs["groups"]["target"]
        t = np.array([r.stats["target"] for r in tgt])
        wtr = np.array([r.stats["nA_train"] / 1000 for r in tgt])
        lift = np.array([r.stats["target"] / (r.stats["nb_train"] / 1000) for r in tgt])
        lev = np.array([r.stats["nAb_train"] / 1000 - r.stats["nA_train"] * r.stats["nb_train"] / 1e6 for r in tgt])
        pool, *_ = read_pool(card, s)
        oh = itz.onehot(pool, vocab).astype(bool)
        A = [(region_mask(oh, r.lhs), oh[r.rhs].to_numpy()) for r in tgt]
        def wconf(w):
            return np.array([(w[a & b].sum() / w[a].sum()) if w[a].sum() > 0 else np.nan for a, b in A])
        def twmae(c, idx):
            idx = np.asarray(idx)
            if len(idx) == 0: return None
            e = np.abs(c[idx] - t[idx]); ok = ~np.isnan(e)
            return round(float(np.sum(wtr[idx][ok] * e[ok]) / np.sum(wtr[idx][ok])), 4)
        base = wconf(np.ones(len(oh)))
        row = dict(dataset=name, seed=s, rules_all=len(allr), closed_itemset=n_closed_x,
                   closed_lhs=n_closed_lhs, target=len(tgt),
                   B_train_wMAE_all=twmae(base, range(len(tgt))))
        variants = {"all": np.arange(len(tgt))}
        for K in (10, 20, 40):
            if K < len(tgt):
                variants[f"lift{K}"] = np.argsort(-lift, kind="stable")[:K]
                variants[f"lev{K}"] = np.argsort(-lev, kind="stable")[:K]
        for v, idx in variants.items():
            w, lam, stuck = rake(oh, [tgt[i] for i in idx], t[idx], iters=200, tol=1e-4)
            c = wconf(w)
            rest = np.setdiff1d(np.arange(len(tgt)), idx)
            row[v] = dict(K=len(idx), ess_frac=round(ess_fraction(w), 4), stuck=int(stuck.sum()),
                          max_w_over_mean=round(float(w.max() / w.mean()), 1),
                          wMAE_selected=twmae(c, idx), wMAE_rest=twmae(c, rest),
                          B_wMAE_rest=twmae(base, rest), wMAE_all=twmae(c, range(len(tgt))))
        res.append(row); print(json.dumps(row), flush=True)
json.dump(res, open(sys.argv[0].replace(".py", f"_{'_'.join(sys.argv[1:])}.json"), "w"), indent=1)
