"""Which items make our rules' itemsets non-closed on the mining half (training side)."""
import json, sys, collections
sys.path.insert(0, "/u/student/2023/es23btech11010/ReTabSyn")
from assoc.cards import load_card
from assoc.data import read_table
from assoc.score import load_rule_sets
R = "/u/student/2023/es23btech11010/ReTabSyn/runs"
for name in sys.argv[1:]:
    card = load_card(name)
    for s in (0, 1, 2):
        rs = load_rule_sets(card, s); itz, vocab = rs["itemizer"], rs["vocabulary"]
        tr = read_table(f"{R}/{name}/data/s{s}/{name}_n1000_s{s}.csv", card)
        mi = tr.iloc[json.load(open(f"{R}/{name}/data/s{s}/mine_idx.json"))].reset_index(drop=True)
        oh = itz.onehot(mi, vocab).astype(bool)
        share = oh.mean()
        allr = [r for g in ("target", "heldout", "hard") for r in rs["groups"][g]]
        cause = collections.Counter(); only_background = 0; nonclosed = 0
        for r in allr:
            X = list(r.lhs) + [r.rhs]
            m = oh[X].all(axis=1).to_numpy()
            extra = [c for c in oh.columns if c not in X and oh.loc[m, c].all()]
            if extra:
                nonclosed += 1
                cause.update(extra)
                if all(share[c] >= 0.85 for c in extra): only_background += 1
        top = [(c, n, round(float(share[c]), 3)) for c, n in cause.most_common(4)]
        print(name, s, f"rules={len(allr)} nonclosed={nonclosed} "
              f"caused_only_by_items_with_share>=0.85={only_background}", top)
