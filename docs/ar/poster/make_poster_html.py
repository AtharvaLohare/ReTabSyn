"""Build the A1 HTML poster: read every number from the finished score files, fill poster_template.html.

Sources (ACTUAL, ReTabSyn's original setting, 1,000 rows + SMOTE, seeds 0-2):
  runs/<d>/phase1/scores/{floor_and_real,A_model,B_model,C_greedy20_model}_s*/score.json   (folder must hold DONE)
  runs/adult/phase2/s0/C_greedy20/{pairs.jsonl,pair_stats.json}                           (the real pair, targets)
  runs/adult/data/s0/adult_n1000_s0.csv                                                   (training rows in Figure 2)
  runs/<d>/phase1/scores/A_model_s*/score.json   (ReTabSyn before its RL stage: Figure 1e)
  docs/ar/poster/iith_logo.png                                                            (embedded in the page)
"Ours" = the 20-relationship stage (C_greedy20). Datasets: adult, bank, hotel, acs_income.
"Real training rows" = floor_and_real: the training rows scored like a generated table (the best a generator can do).
All damage numbers are on the target relationships.

Run from the repo root:  python docs/ar/poster/make_poster_html.py   ->  docs/ar/poster/poster.html
"""
import base64
import csv
import json
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATASETS = [("adult", "Adult"), ("bank", "Bank"), ("hotel", "Hotel"), ("acs_income", "ACS Income")]
LABELS = {"floor": "floor_and_real", "A": "A_model", "B": "B_model", "C": "C_greedy20_model"}
SEEDS = (0, 1, 2)
EDGES = [0.0, 0.5, 0.6, 0.7, 0.8, 0.9, 0.97, 1.001]   # bands of real (held-out) strength for the averaged lines
MIN_BAND = 5                                          # a band with fewer relationships is not drawn
SOFT = (0.70, 0.97)                                   # soft relationships: held-out strength in this range (assoc/metrics.py)
SOFT_EDGES = [0.0, 0.70, 0.80, 0.90, 0.97, 0.99, 1.001]  # bands of table strength for Figure 1(e); >= 0.99 is hardened
SOFT_LABELS = ["< 0.70", "0.70–0.80", "0.80–0.90", "0.90–0.97", "0.97–0.99", "≥ 0.99"]


def load(d, lab, s):
    f = ROOT / "runs" / d / "phase1" / "scores" / f"{lab}_s{s}"
    if not (f / "DONE").exists():
        raise SystemExit(f"not finished: {f}")
    return json.loads((f / "score.json").read_text())


def pct(v):
    return f"{v:.0%}".replace("-", "−")


def num(v, fmt):
    return format(v, fmt).replace("-", "−")


def bands(pts):
    out = []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        b = [(x, y) for x, y in pts if lo <= x < hi]
        if len(b) >= MIN_BAND:
            out.append([round(mean(x for x, _ in b), 4), round(mean(y for _, y in b), 4), len(b)])
    return out


def assoc(rules):
    """Error E, hardened H, exceptions kept R over per-rule records, exactly as assoc/metrics.calibration_metrics."""
    ok = [r for r in rules if r["test"]["nA"] > 0 and (r.get("table") or {}).get("nA", 0) > 0]
    ct = [r["test"]["conf"] for r in ok]
    cs = [r["table"]["conf"] for r in ok]
    w = [r["test"]["w"] for r in ok]
    soft_i = [i for i, c in enumerate(ct) if SOFT[0] <= c <= SOFT[1]]
    return dict(E=sum(wi * abs(a - b) for wi, a, b in zip(w, cs, ct)) / sum(w),
                H=mean(cs[i] >= 0.99 for i in soft_i),
                R=median((1 - cs[i]) / max(1 - ct[i], 1e-9) for i in soft_i))


def raked(key, s):
    """The 20 relationships CaRTS rakes on in this run."""
    st = json.loads((ROOT / "runs" / key / "phase2" / f"s{s}" / "C_greedy20" / "pair_stats.json").read_text())
    return {k["rule"] for k in st["rule_selection"]["kept"]}


rows, scatter, runs, n_found = [], [], [], []
soft = {"floor": [], "A": [], "B": []}   # table strength of every soft relationship, all datasets and seeds
for key, name in DATASETS:
    seeds, pts = [], {"floor": [], "B": []}
    for s in SEEDS:
        r, keep = {}, raked(key, s)
        for short, lab in LABELS.items():
            sc = load(key, lab, s)
            t, h = sc["association"]["target"], sc["association"]["heldout"]
            pr = sc["per_rule"]
            on20 = assoc([x for x in pr["target"] if x["rule"] in keep])
            others = assoc([x for x in pr["target"] if x["rule"] not in keep] + pr["heldout"])
            r[short] = dict(E=t["wMAE"], Eh=h["wMAE"], H=t["hardening_rate"], R=t["exception_retention"],
                            E20=on20["E"], H20=on20["H"], R20=on20["R"], Eo=others["E"],
                            auc=(sc.get("utility") or {}).get("primary"),
                            parse=(sc.get("sampling") or {}).get("parse_failure_rate"))
            if short == "B":
                n_found.append(len(pr["target"]))
            if short in soft:
                for rule in sc["per_rule"]["target"]:
                    tab = rule.get("table") or {}
                    if SOFT[0] <= rule["test"]["conf"] <= SOFT[1] and tab.get("nA", 0) > 0:
                        soft[short].append(tab["conf"])
            if short in pts:
                for rule in sc["per_rule"]["target"]:
                    c = (rule.get("table") or {}).get("conf")
                    if c is not None:
                        pts[short].append((rule["test"]["conf"], c))
                        if short == "B" and s == SEEDS[0]:          # dots: one seed, to keep the plots readable
                            scatter.append((name, round(rule["test"]["conf"], 4), round(c, 4)))
        seeds.append(r)
        runs.append(r)
    m = lambda who, k: mean(x[who][k] for x in seeds)
    G = mean((x["B"]["E"] - x["C"]["E"]) / (x["B"]["E"] - x["floor"]["E"]) for x in seeds)
    Gh = mean((x["B"]["Eh"] - x["C"]["Eh"]) / (x["B"]["Eh"] - x["floor"]["Eh"]) for x in seeds)
    G20 = mean((x["B"]["E20"] - x["C"]["E20"]) / (x["B"]["E20"] - x["floor"]["E20"]) for x in seeds)
    Go = mean((x["B"]["Eo"] - x["C"]["Eo"]) / (x["B"]["Eo"] - x["floor"]["Eo"]) for x in seeds)
    rows.append(dict(name=name, floor=m("floor", "E"), B=m("B", "E"), C=m("C", "E"), G=G, Gh=Gh,
                     A=m("A", "E"), HF=m("floor", "H"), HA=m("A", "H"), HB=m("B", "H"), HC=m("C", "H"),
                     RF=m("floor", "R"), RA=m("A", "R"), RB=m("B", "R"), RC=m("C", "R"),
                     dauc_rl=mean(x["B"]["auc"] - x["A"]["auc"] for x in seeds),
                     dauc_ours=mean(x["C"]["auc"] - x["B"]["auc"] for x in seeds),
                     pB=m("B", "parse"), pC=m("C", "parse"),
                     f20=m("floor", "E20"), b20=m("B", "E20"), c20=m("C", "E20"), g20=G20, go=Go,
                     HB20=m("B", "H20"), HC20=m("C", "H20"), RB20=m("B", "R20"), RC20=m("C", "R20"),
                     bands=dict(real=bands(pts["floor"]), retab=bands(pts["B"]))))

# the real pair from our run (Adult, seed 0)
pairs = [json.loads(l) for l in open(ROOT / "runs/adult/phase2/s0/C_greedy20/pairs.jsonl")]
div = lambda p, a, b: ("marital-status is Divorced" in p["chosen"] and "marital-status is Divorced" in p["rejected"]
                       and f"sex is {a}" in p["chosen"] and f"sex is {b}" in p["rejected"])
div_m = [p for p in pairs if div(p, "Male", "Female")]
div_f = [p for p in pairs if div(p, "Female", "Male")]
ex_pair = next(p for p in div_m if p["prompt"] == "age is 44,")

# Figure 2 example values (Adult, seed 0, ACTUAL): three real training rows, the targets and the pair
SHOW = {"Married-civ-spouse": "Married", "<=50K": "≤50K"}
COLS = ("age", "marital-status", "sex", "income")
show = lambda d: [SHOW.get(d[c], d[c]) for c in COLS]
train = list(csv.DictReader(open(ROOT / "runs/adult/data/s0/adult_n1000_s0.csv")))
parse = lambda text: dict(part.strip().split(" is ", 1) for part in text.split(",") if " is " in part)
stats = json.loads((ROOT / "runs/adult/phase2/s0/C_greedy20/pair_stats.json").read_text())
target = {l["rule"]: l["target"] for l in stats["rake"]["lambdas"]}
R_DF, R_MM = "{marital-status=Divorced} -> {sex=Female}", "{marital-status=Married-civ-spouse} -> {sex=Male}"
hard_pos = show(train[11])
fig = dict(
    train=[show(train[i]) for i in (11, 20, 9)],
    hard=[hard_pos, hard_pos[:3] + [">50K" if hard_pos[3] == "≤50K" else "≤50K"]],
    targets=[["Divorced → Female", f"{target[R_DF]:.2f}"], ["Married → Male", f"{target[R_MM]:.2f}"]],
    n_targets=stats["rake"]["n_rules"], n_mined=stats["rule_selection"]["n_rules"], pool=f"{stats['pool_rows'] // 1000}k",
    soft=[show(parse(ex_pair["prompt"] + ex_pair["chosen"])), show(parse(ex_pair["prompt"] + ex_pair["rejected"]))],
    lam=f"{ex_pair['lam']:.2f}", q=round(ex_pair["pref_prob"], 2), prompt=ex_pair["prompt"])

rng = lambda vals, f: f"{f(min(vals))}–{f(max(vals))}"
span = lambda vals, f: f(min(vals)) if f(min(vals)) == f(max(vals)) else f"{f(min(vals))}–{f(max(vals))}"
share = lambda xs: [sum(lo <= x < hi for x in xs) / len(xs) for lo, hi in zip(SOFT_EDGES[:-1], SOFT_EDGES[1:])]
soft_fig = dict(labels=SOFT_LABELS, n=len(soft["B"]), real=share(soft["floor"]), pre=share(soft["A"]), retab=share(soft["B"]))
hidden = sum(1 for _, x, y in scatter if x < 0.3 or y < 0.3)
V = {
    "N_RUNS": str(len(runs)),
    "C_LT_B": str(sum(r["C"]["E"] < r["B"]["E"] for r in runs)),          # all relationships, as in Table 1
    "C20_LT_B": str(sum(r["C"]["E20"] < r["B"]["E20"] for r in runs)),     # the 20 it trains on
    "CO_LT_B": str(sum(r["C"]["Eo"] < r["B"]["Eo"] for r in runs)),
    "GO_RANGE": rng([r["go"] for r in rows], pct),
    "N_FOUND": f"{min(n_found)}–{max(n_found)}",
    "CH_LT_B": str(sum(r["C"]["Eh"] < r["B"]["Eh"] for r in runs)),
    "G_MEAN": pct(mean(r["G"] for r in rows)),
    "G20_MEAN": pct(mean(r["g20"] for r in rows)),
    "SPLIT_RUNS": (lambda a, b, n: f"{a} of {n} runs each" if a == b else f"{a} and {b} of {n} runs")(
        sum(r["C"]["E20"] < r["B"]["E20"] for r in runs), sum(r["C"]["Eo"] < r["B"]["Eo"] for r in runs), len(runs)),
    "GH_RANGE": f"{pct(min(r['Gh'] for r in rows))} to {pct(max(r['Gh'] for r in rows))}",
    "AUC_OURS": num(max(abs(r["dauc_ours"]) for r in rows), ".3f"),
    "AUC_RL": num(max(abs(r["dauc_rl"]) for r in rows), ".3f"),
    "PARSE_DOWN": str(sum(r["pC"] < r["pB"] for r in rows)),
    "N_SET": str(len(rows)),
    "E_RATIO": rng([r["B"] / r["floor"] for r in rows], lambda v: f"{v:.1f}"),
    "H_RANGE": rng([r["HB"] for r in rows], pct),
    "PRE_HARD": pct(max(r["A"]["H"] for r in runs)),
    "PRE_E": rng([r["A"] for r in rows], lambda v: f"{v:.3f}"),
    "LOST_RANGE": rng([1 - r["RB"] for r in rows], pct),
    "PAIR_PROMPT": ex_pair["prompt"], "PAIR_Q": f"{ex_pair['pref_prob']:.2f}",
    "PAIR_M": str(len(div_m)), "PAIR_F": str(len(div_f)), "PAIR_N": f"{len(pairs):,}",
    "HIDDEN": str(hidden), "N_POINTS": f"{len(scatter):,}",
    "TABLE2": "\n".join(
        f"<tr><th>{r['name']}</th><td>{r['floor']:.3f}</td><td>{r['B']:.3f} → <b>{r['C']:.3f}</b></td><td><b>{pct(r['G'])}</b></td>"
        f"<td>{pct(r['HB'])} → <b>{pct(r['HC'])}</b></td><td>{r['RB']:.2f} → <b>{r['RC']:.2f}</b></td>"
        f"<td>{num(r['dauc_ours'], '+.3f')}</td></tr>" for r in rows),
    "SUBFIGS": "\n".join(
        f"<figure><svg id=\"mini{i}\" viewBox=\"0 0 470 {424 if i < 2 else 466}\" role=\"img\" aria-label=\"({'abcd'[i]}) {r['name']}: "
        f"each relationship's held-out real strength against its strength in ReTabSyn's table and in the real training rows\"></svg>"
        f"</figure>" for i, r in enumerate(rows)),
    "TABLE1": "\n".join(   # per dataset: real training rows | ReTabSyn, for E, H and R, plus the DPO stage's AUROC change
        f"<tr><th>{r['name']}</th><td>{r['floor']:.3f}</td><td class=\"rt\">{r['B']:.3f}</td>"
        f"<td>{pct(r['HF'])}</td><td class=\"rt\">{pct(r['HB'])}</td>"
        f"<td>{r['RF']:.2f}</td><td class=\"rt\">{r['RB']:.2f}</td><td>{num(r['dauc_rl'], '+.3f')}</td></tr>"
        for r in rows),
    "N_SOFT": f"{len(soft['floor']):,}", "N_SOFT_MISSING": str(len(soft["floor"]) - len(soft["B"])),
    "DATA": json.dumps({"scatter": scatter, "rows": rows, "fig": fig, "soft": soft_fig, "edges": EDGES}, separators=(",", ":")),
    "LOGO": "data:image/png;base64," + base64.b64encode((HERE / "iith_logo.png").read_bytes()).decode(),
}
html = (HERE / "poster_template.html").read_text()
for k, v in V.items():
    html = html.replace("{{" + k + "}}", v)
left = [t for t in html.split("{{")[1:]]
assert not left, f"unfilled placeholders: {[t[:20] for t in left]}"
(HERE / "poster.html").write_text(html)
print("wrote poster.html;", {k: v for k, v in V.items() if k not in ("DATA", "SUBFIGS", "TABLE1", "TABLE2", "LOGO")})
print("figure 2:", fig)
print("figure 1(e):", {k: ([round(x, 3) for x in v] if isinstance(v, list) and k != "labels" else v) for k, v in soft_fig.items()}, "per model n:", {k: len(v) for k, v in soft.items()})
for r in rows:
    print(r["name"], "real-rows bands", r["bands"]["real"], "\n   ReTabSyn bands", r["bands"]["retab"])
