import json, re
SP = "/u/student/2023/es23btech11010/ReTabSyn/docs/ar/slides"
G = {}
exec(open(SP + "/slides_gen/page.py").read().split('ra, rh_a, rb, rh_b = rep_("adult", "target")')[0], G)
FF = G["F"]
T, L, R, C, bar, legend, marker = G["T"], G["L"], G["R"], G["C"], FF["bar"], FF["legend"], G["marker"]
INK, BODY, MUTED, GRID, RULE = FF["INK"], FF["BODY"], FF["MUTED"], FF["GRID"], FF["RULE"]
BLUE, BLUE_T, ORANGE, AGREY = FF["BLUE"], FF["BLUE_T"], FF["ORANGE"], FF["AGREY"]
LBLUE = "#8EADD8"
D1 = G["D"]                                     # v1: 1,000 + 5,000 SMOTE
D2 = json.load(open(SP + "/deck/data_v2.json"))  # v2: 6,000 real rows
mean = lambda a: sum(a) / len(a)
for _d in ("adult", "bank"):
    _runs = [json.load(open(f"/u/student/2023/es23btech11010/ReTabSyn/runs/{_d}/phase1/scores/C_greedy20_model_s{_s}/score.json")) for _s in range(3)]
    D1[_d]["metrics"]["C20"] = {g: [r["association"][g]["wMAE"] for r in _runs] for g in ("target", "heldout")}
    D1[_d]["metrics"]["C20"]["utility"] = [r["utility"]["primary"] for r in _runs]
    for _k, _m in (("exaggeration", "exaggeration"), ("retention", "exception_retention"), ("hardening", "hardening_rate")):
        D1[_d]["metrics"]["C20"][_k] = [r["association"]["target"][_m] for r in _runs]
for _d in ("adult_n6000", "bank_n6000"):
    _runs = [json.load(open(f"/u/student/2023/es23btech11010/ReTabSyn/runs/{_d}/phase1/scores/C_greedy20_model_s{_s}/score.json")) for _s in range(3)]
    _M = {g: [r["association"][g]["wMAE"] for r in _runs] for g in ("target", "heldout")}
    _M.update({"utility": [r["utility"]["primary"] for r in _runs], "parse": [r["sampling"]["parse_failure_rate"] for r in _runs]})
    for _k, _m in (("exaggeration", "exaggeration"), ("retention", "exception_retention"), ("hardening", "hardening_rate")):
        _M[_k] = [r["association"]["target"][_m] for r in _runs]
    D2[_d]["metrics"]["C20"] = _M
def _lev(d):
    vals = []
    for _s in range(3):
        g = lambda lab, grp: json.load(open(f"/u/student/2023/es23btech11010/ReTabSyn/runs/{d}/phase1/scores/{lab}_s{_s}/score.json"))["association"][grp]["wMAE"]
        vals.append((g("B_model", "target") - g("C_" + "top20_model", "target")) / (g("B_model", "target") - g("floor_and_real", "target")))
    return sum(vals) / 3
LEV = {d: _lev(d) for d in ("adult", "bank", "adult_n6000", "bank_n6000")}
TRIAL = json.load(open(SP + "/selection/trial_adult.json")) + json.load(open(SP + "/selection/trial_bank_adult_n6000_bank_n6000.json"))
P = lambda v: f"{round(v * 100)}%"
NAMES = {"adult_n6000": "Adult", "bank_n6000": "Bank", "adult": "Adult", "bank": "Bank"}
FILL = {"A": AGREY, "B": ORANGE, "C": LBLUE, "C20": BLUE}
LEG4 = [("line", INK, "real training rows (floor)"), ("sq", AGREY, "A"), ("sq", ORANGE, "B"), ("sq", LBLUE, "C"), ("sq", BLUE, "C, 20 rules")]
def m(d, k, key, D=D2): return mean(D[d]["metrics"][k][key])
def rep(d, k, g, D=D2):
    M = D[d]["metrics"]
    return [(M["B"][g][s] - M[k][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]

# ---- what changed: pipeline diagram
def changed_svg():
    OA = "#9AA0A8"
    o = []
    def box(x, y, w, h, name, lines, kind):
        if kind == "orig": o.append(R(x, y, w, h, "#FFFFFF", "#B9BFC7", 1.5, 10))
        elif kind == "hero": o.append(R(x, y, w, h, BLUE, BLUE, 1.5, 10))
        elif kind == "light": o.append(R(x, y, w, h, "#E3EBF6", LBLUE, 1.5, 10))
        elif kind == "gone": o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#F6F7F9" stroke="#B9BFC7" stroke-width="1.5" stroke-dasharray="7 6"/>')
        else: o.append(R(x, y, w, h, BLUE_T, BLUE, 2, 10))
        hero = kind == "hero"
        cx = x + w / 2
        nc = "#FFFFFF" if hero else (MUTED if kind == "gone" else INK)
        if lines:
            o.append(T(cx, y + 36, name, 23, nc, "middle", 700))
            for j, l in enumerate(lines): o.append(T(cx, y + 66 + j * 25, l, 20, "#D6E2F3" if hero else (MUTED if kind == "gone" else BODY), "middle"))
        else:
            o.append(T(cx, y + h / 2 + 8, name, 22, nc, "middle", 700))
    box(236, 20, 630, 92, "Rule mining on the 6,000 rows", ["279–288 (Adult) and 426–441 (Bank) validated rules per seed"], "new")
    box(944, 20, 236, 92, "20 rules", ["of the target rules"], "new")
    box(0, 210, 206, 110, "Training rows", ["6,000 real rows", "(was 1,000 + SMOTE)"], "new")
    box(236, 228, 206, 74, "SMOTE", ["no longer used"], "gone")
    o.append(L(244, 236, 434, 294, "#C3C8CF", 1.5))
    box(472, 210, 206, 110, "A · GReaT", ["fine-tuned GPT-2"], "orig")
    box(708, 210, 206, 110, "B · ReTabSyn DPO", ["unchanged"], "orig")
    box(944, 200, 236, 58, "C, 20 rules", [], "hero")
    box(944, 272, 236, 58, "C", [], "light")
    box(1260, 210, 260, 110, "Audit", ["same test split,", "every rule scored"], "new")
    o.append(f'<path d="M206,240 Q339,150 470,240" fill="none" stroke="{OA}" stroke-width="1.75" marker-end="url(#cg-ao)"/>')
    o.append(T(339, 186, "SMOTE skipped", 19, MUTED, "middle"))
    o.append(L(678, 265, 706, 265, OA, 1.75, "cg-ao"))
    o.append(f'<path d="M914,265 H929 V229 H942 M929,265 V301 H942" fill="none" stroke="{OA}" stroke-width="1.75"/>')
    o.append(L(930, 229, 942, 229, OA, 1.75, "cg-ao")); o.append(L(930, 301, 942, 301, OA, 1.75, "cg-ao"))
    o.append(f'<path d="M1180,229 H1220 V265 M1180,301 H1220 V265" fill="none" stroke="{OA}" stroke-width="1.75"/>')
    o.append(L(1220, 265, 1258, 265, OA, 1.75, "cg-ao"))
    o.append(f'<path d="M103,210 V66 H234" fill="none" stroke="{BLUE}" stroke-width="1.75" marker-end="url(#cg-ab)"/>')
    o.append(L(866, 66, 942, 66, BLUE, 1.75, "cg-ab"))
    o.append(L(1062, 112, 1062, 198, BLUE, 1.75, "cg-ab"))
    o.append(T(1074, 160, "its 20 targets", 19, BLUE))
    ly = 392
    o.append(R(0, ly - 14, 22, 18, BLUE_T, BLUE, 2, 4)); o.append(T(32, ly, "new or changed", 20, BODY))
    o.append(R(220, ly - 14, 22, 18, "#FFFFFF", "#B9BFC7", 1.5, 4)); o.append(T(252, ly, "unchanged", 20, BODY))
    o.append(f'<rect x="390" y="{ly - 14}" width="22" height="18" rx="4" fill="#F6F7F9" stroke="#B9BFC7" stroke-dasharray="4 3"/>'); o.append(T(422, ly, "removed", 20, BODY))
    defs = marker("cg-ao", OA) + marker("cg-ab", BLUE)
    return f'<svg role="img" aria-label="What changed in the pipeline" viewBox="0 0 1664 410" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{"".join(o)}</svg>'

# ---- four measures, A against B at 6,000 rows (pop in one at a time)
SPECS = [("utility", "Utility", "mean AUROC", "higher is better", (0.6, 0.9), [0.6, 0.7, 0.8, 0.9], lambda v: f"{v:.3f}", "barely moves"),
         ("target", "Rule error", "target-rule wMAE", "lower is better", (0, 0.18), [0, 0.05, 0.1, 0.15], lambda v: f"{v:.3f}", "grows several times over"),
         ("hardening", "Hardening rate", "soft rules made near-certain", "lower is better", (0, 0.55), [0, 0.25, 0.5], lambda v: f"{round(v * 100)}%", "from none to many"),
         ("retention", "Exception retention", "real exceptions kept", "1.0 is right", (0, 1.05), [0, 0.5, 1.0], lambda v: f"{v:.2f}", "most exceptions disappear")]
def panel(k, spec):
    key, name, what, good, dom, ticks, fmt, gist = spec
    W, H = 820, 236
    x0, x1 = 110, 560
    X = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
    o = []
    for t in ticks:
        o.append(L(X(t), 34, X(t), 196, GRID, 1.5)); o.append(T(X(t), 226, fmt(t), 20, MUTED, "middle"))
    for j, d in enumerate(("adult_n6000", "bank_n6000")):
        y = 76 + j * 84
        a, b, r = m(d, "A", key), m(d, "B", key), m(d, "floor", key)
        o.append(T(0, y + 8, NAMES[d], 24, INK, weight=700))
        o.append(L(X(r), y - 20, X(r), y + 20, INK, 4))
        o.append(L(X(a), y, X(b), y, "#D3D7DC", 4, cap="round"))
        o.append(C(X(a), y, 12, AGREY, "#FFFFFF"))
        o.append(f'<circle class="slide" style="--dx:{X(a) - X(b):.1f}px" cx="{X(b):.1f}" cy="{y}" r="12" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="3"/>')
        o.append(T(600, y + 8, fmt(a), 24, MUTED)); o.append(T(600 + len(fmt(a)) * 13 + 12, y + 8, "→ " + fmt(b), 24, INK, weight=700))
    svg = f'<svg role="img" aria-label="{name}: before and after DPO, 6,000 rows" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'
    return (f'<div class="mp mp{k}"><div class="ph">{k}. {name}</div><div class="mbody">'
            f'<div class="mhd"><span><b>{k}. {name}</b> <span class="muted">· {what}</span></span><span class="good">{good}</span></div>'
            f'{svg}<p class="gist">DPO: {gist}.</p></div></div>')

def walkfig(fid, n, inner, caption, labels, cls="", pre=""):
    btns = "".join(f'<button type="button" data-step="{i + 1}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>' for i, lab in enumerate(labels))
    return (f'<figure class="fig wide walkfig {cls}" data-walk="{fid}" tabindex="0" aria-label="Step-through figure">'
            f'<div class="walk"><div class="steps" role="group" aria-label="Steps">{btns}</div>'
            f'<button type="button" class="nav-btn prev">‹ Back</button><button type="button" class="nav-btn primary next">Next ›</button><span class="stepcount"></span></div>'
            f'<p class="stepnote"></p>{pre}<div class="sx">{inner}</div><figcaption><b>Figure {n}.</b> {caption}</figcaption></figure>')

# ---- results: floor + A, then B, then C, then C_greedy20
def results4(d, fid, D=D2, rows="6,000 rows"):
    W, H = 1664, 540
    M = D[d]["metrics"]
    allv = [v for k in ("floor", "A", "B", "C", "C20") for g in ("target", "heldout") for v in M[k][g]]
    ymax = -(-max(allv) * 1.12 // 0.05) * 0.05
    y0, ph = 150, 316; base = y0 + ph
    Y = lambda v: base - v / ymax * ph
    pw, bw, gap = 760, 30, 4; gw = pw / 4
    parts, top = [f'<defs>{marker("rp-" + fid, BLUE)}</defs>', legend(LEG4, gap=26)], []
    groups, fades = {k: [] for k in ("A", "B", "C", "C20")}, {k: [] for k in ("B", "C", "C20")}
    t = 0.0
    while t <= ymax + 1e-9:
        parts.append(L(64, Y(t), W, Y(t), GRID, 1.5)); parts.append(T(50, Y(t) + 7, f"{t:.2f}", 20, MUTED, "end")); t += 0.05
    for pi, (g, head) in enumerate((("target", "Target rules"), ("heldout", "Held-out rules"))):
        x0 = 80 + pi * (pw + 64)
        rc, r20 = rep(d, "C", g, D), rep(d, "C20", g, D)
        parts.append(T(x0, 84, head, 26, INK, weight=700))
        fades["C"].append(T(x0, 116, f"C repairs {P(mean(rc))} of B’s damage", 22, MUTED))
        fades["C20"].append(T(x0 + 330, 116, f"C, 20 rules: {P(mean(r20))}", 22, INK, weight=700))
        parts.append(L(x0 + gw * 3, y0 - 10, x0 + gw * 3, base, RULE, 1.5))
        for gi in range(4):
            cx = x0 + gw * (gi + 0.5); bx0 = cx - (4 * bw + 3 * gap) / 2
            v = {k: (mean(M[k][g]) if gi == 3 else M[k][g][gi]) for k in ("floor", "A", "B", "C", "C20")}
            for j, k in enumerate(("A", "B", "C", "C20")):
                x = bx0 + j * (bw + gap)
                groups[k].append(bar(x, base, Y(v[k]), bw, FILL[k]))
                if gi == 3 and k in ("B", "C20"):
                    fades[k].append(T(x + bw / 2, Y(v[k]) - 10, f"{v[k]:.3f}", 19, INK, "middle", 700))
            top.append(L(bx0 - 8, Y(v["floor"]), bx0 + 4 * bw + 3 * gap + 8, Y(v["floor"]), INK, 3))
            top.append(T(cx, base + 34, "Mean" if gi == 3 else f"Seed {gi}", 22, INK if gi == 3 else BODY, "middle", 700 if gi == 3 else 400))
        top.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    def grow(p): return p.replace("<path ", '<path class="grow" ', 1)
    g = "".join(f'<g class="g{k}">{"".join(grow(b) for b in groups[k])}<g class="fade">{"".join(fades.get(k, []))}</g></g>' for k in ("A", "B", "C", "C20"))
    return (f'<svg id="{fid}" data-step="1" role="img" aria-label="{NAMES[d]}, {rows}: rule wMAE for A, B, C and C with 20 rules" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            + "".join(parts) + g + "".join(top) + "</svg>")

# ---- raking: share of B's rows that carry weight (ESS), all target rules against the top 20
def ess_svg():
    W, H = 1664, 380
    o = [legend([("sq", LBLUE, "C: raking on all target rules"), ("sq", BLUE, "C_greedy20: raking on the top 20")], gap=40)]
    y0, ph = 70, 230; base = y0 + ph
    Y = lambda v: base - v * ph
    for t in (0, 0.25, 0.5, 0.75, 1.0):
        o.append(L(64, Y(t), W, Y(t), GRID, 1.5)); o.append(T(50, Y(t) + 7, f"{int(t * 100)}%", 20, MUTED, "end"))
    bw = 44
    for pi, d in enumerate(("adult_n6000", "bank_n6000")):
        x0, pw = 80 + pi * 824, 760
        o.append(T(x0, 52, NAMES[d], 26, INK, weight=700))
        for s in range(3):
            cx = x0 + pw / 3 * (s + 0.5)
            for j, st in enumerate(("C", "C_greedy20")):
                v = D2[d]["ess"][st][s]["ess_fraction"]
                x = cx - bw - 3 + j * (bw + 6)
                o.append(bar(x, base, Y(v), bw, LBLUE if st == "C" else BLUE))
                o.append(T(x + bw / 2, Y(v) - 10, f"{v * 100:.0f}%" if v >= 0.095 else f"{v * 100:.1f}%", 19, INK, "middle", 700))
            o.append(T(cx, base + 32, f"Seed {s}", 21, BODY, "middle"))
        o.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    return f'<svg role="img" aria-label="Effective share of B’s rows after raking" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'

def side_tables():
    spec = [("Target rules: damage repaired", "rep_t"), ("Held-out rules: damage repaired", "rep_h"), ("Exaggeration (0 is right)", "exaggeration"),
            ("Exception retention (1.0 is right)", "retention"), ("Hardening rate (0% is right)", "hardening"), ("Utility (mean AUROC)", "utility")]
    def cell(d, k, key):
        if key == "rep_t": return "–" if k in ("floor", "B") else P(mean(rep(d, k, "target")))
        if key == "rep_h": return "–" if k in ("floor", "B") else P(mean(rep(d, k, "heldout")))
        v = m(d, k, key)
        return {"exaggeration": f"{v:+.3f}", "retention": f"{v:.2f}", "hardening": f"{round(v * 100)}%", "utility": f"{v:.3f}"}[key]
    out = []
    for n, d in ((3, "adult_n6000"), (4, "bank_n6000")):
        CC = {"floor": "", "B": "", "C": "", "C20": " class='c'"}
        rows = "".join(f"<tr><td class='l'>{lab}</td>" + "".join(f"<td{CC[k]}>{cell(d, k, key)}</td>" for k in ("floor", "B", "C", "C20")) + "</tr>" for lab, key in spec)
        out.append(f'<div class="npanel"><div class="nph">Table {n} · {NAMES[d]}, 6,000 rows, mean of 3 seeds</div><div class="tbl"><table class="bk nt">'
                   f"<thead><tr><th class='l'>Measure</th><th>Real rows</th><th>B</th><th>C</th><th class='c'>C_greedy20</th></tr></thead><tbody>{rows}</tbody></table></div></div>")
    return '<div class="numgrid2">' + "".join(out) + "</div>"

# ---- pages
pages = []
def page(pid, label, body, cls=""): pages.append((pid, label, body, cls))
def title(n, text, lead=None):
    l = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="ptitle"><h2><span class="n">{n}</span>{text}</h2></div>{l}'

page("title", "Title", '''<div class="titlepage">
  <div class="tp-kicker">Progress review</div>
  <h1>Calibrating ReTabSyn’s association rules: more real rows, fewer rules</h1>
  <div class="tp-rule"></div>
  <div class="tp-meta"><b>Atharva Lohare</b><span>November 2026</span></div>
</div>''', "titlep")

v1t = {d: (P(mean(rep(d, "C", "target", D1)))) for d in ("adult", "bank")}
page("recap", "1 · Since last time", title("1", "Since last time") + f'''<ol class="timeline">
  <li><div class="when">Last meeting</div><div class="what"><b>DPO damages the rules; Stage C repairs about half</b><span>With 1,000 real rows plus 5,000 SMOTE rows, ReTabSyn’s DPO made rule confidences about 3× less accurate, and Stage C repaired {v1t["adult"]} (Adult) and {v1t["bank"]} (Bank) of that damage.</span></div></li>
  <li class="now"><div class="when">Your suggestions</div><div class="what"><b>What we changed</b>
    <ol class="abc">
      <li><span><b>6,000 real rows, no SMOTE.</b> New runs on Adult and Bank with 6,000 original training rows and the same test split. <a href="#change" data-goto="change">Section 2</a></span></li>
      <li><span><b>Fewer rules.</b> Stage C calibrated on just 20 of the target rules. Closed itemsets were tested and not used. <a href="#all4" data-goto="all4">Section 5.5</a></span></li>
      <li><span><b>Where the metrics come from.</b> Standard measures with their sources, and the ones we defined. <a href="#sources" data-goto="sources">Section 3</a></span></li>
    </ol></div></li>
  <li><div class="when">Also run</div><div class="what"><b>Both training settings</b><span>C, with all target rules and with 20 rules, on 1,000 real rows plus 5,000 SMOTE rows, and with 6,000 real rows, on Adult and Bank. <a href="#all4" data-goto="all4">Section 5.5</a></span></div></li>
</ol>''')

page("change", "2 · What changed", title("2", "What changed in the pipeline",
     lead="ReTabSyn’s stages run as before. The training data, the rules Stage C calibrates on, and therefore the floor, change.")
     + '<figure class="fig wide tall"><div class="sx">' + changed_svg() + '</div><figcaption><b>Figure 1.</b> The v2 pipeline. SMOTE is skipped, every model trains on 6,000 real rows, and Stage C rakes B’s rows on 20 of the target rules; both versions of C are scored on every rule.</figcaption></figure>')

page("sources", "3 · Where the metrics come from", title("3", "Where the metrics come from") + '''<div class="numgrid2">
  <div class="npanel"><div class="nph">Standard measures, as defined in the literature</div>
    <table class="bk nt src"><tbody>
      <tr><td class="l"><b>Support, confidence, lift</b></td><td class="l">Agrawal, Imieliński and Swami, SIGMOD 1993; lift as interest: Brin et al., SIGMOD 1997</td></tr>
      <tr><td class="l"><b>FP-growth</b></td><td class="l">Han, Pei and Yin, SIGMOD 2000</td></tr>
      <tr><td class="l"><b>Mine on one half, test on the other</b></td><td class="l">Webb, Machine Learning 2007; Holm 1979; Wilson 1927</td></tr>
      <tr><td class="l"><b>Raking, effective sample size</b></td><td class="l">Deming and Stephan 1940; Kish 1965</td></tr>
      <tr><td class="l"><b>Utility (train synthetic, test real)</b></td><td class="l">Esteban, Hyland and Rätsch 2017</td></tr>
    </tbody></table></div>
  <div class="npanel"><div class="nph">Defined by us, from those pieces</div>
    <table class="bk nt src"><tbody>
      <tr><td class="l"><b>wMAE of rule confidence</b></td><td class="l">A calibration error with each rule’s region as a bin, weighted like ECE (Guo et al., ICML 2017); closest theory: multicalibration (Hébert-Johnson et al., ICML 2018)</td></tr>
      <tr><td class="l"><b>Exaggeration, exception retention, hardening rate, floor</b></td><td class="l">New; motivated by DPO making preferences deterministic (Azar et al. 2024) and reducing diversity (Kirk et al. 2024)</td></tr>
      <tr><td class="l"><b>Closest prior work</b></td><td class="l">Rule mining to evaluate synthetic records (Baowaly et al., JAMIA 2019); rules preserved or weakened in LLM tables (Yang et al., ACL 2026)</td></tr>
    </tbody></table>
    <p class="nnote">Earlier evaluations ask whether a rule is still present. Ours ask whether its percentage is right, which is what DPO breaks.</p></div>
</div>''')

dmg_labels = ["Start", "1. Utility", "2. Rule error", "3. Hardening", "4. Exceptions"]
FIG_DMG = ('<figure class="fig wide walkfig" data-walk="dmg6" tabindex="0" aria-label="Step-through figure">'
           '<div class="walk"><div class="steps" role="group" aria-label="Steps">'
           + "".join(f'<button type="button" data-step="{i + 1}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>' for i, lab in enumerate(dmg_labels))
           + '</div><button type="button" class="nav-btn prev">‹ Back</button><button type="button" class="nav-btn primary next">Next ›</button><span class="stepcount"></span></div>'
           '<p class="stepnote"></p>'
           '<div class="legend sans"><span><i class="dot" style="background:#B3B8BF"></i>A: before DPO</span><span><i class="dot" style="background:#C4663A"></i>B: ReTabSyn DPO</span><span><i class="tick"></i>real data</span><span class="muted">6,000 rows, means of 3 seeds</span></div>'
           f'<div class="mgrid" id="dmg6" data-step="1">{"".join(panel(k + 1, s) for k, s in enumerate(SPECS))}</div>'
           '<figcaption><b>Figure 2.</b> What ReTabSyn’s DPO does with 6,000 real rows, one measure at a time.</figcaption></figure>')
ratio = {d: m(d, "B", "target") / m(d, "floor", "target") for d in D2}
ratio1 = {d: mean(D1[d]["metrics"]["B"]["target"]) / mean(D1[d]["metrics"]["floor"]["target"]) for d in D1}
page("audit", "4 · The audit at 6,000 rows", title("4", "The damage persists with 6,000 real rows",
     lead=f"B’s rule error is {ratio['adult_n6000']:.1f}× the floor on Adult and {ratio['bank_n6000']:.1f}× on Bank, against {ratio1['adult']:.1f}× and {ratio1['bank']:.1f}× with SMOTE. Removing SMOTE does not remove the problem.")
     + FIG_DMG)

for d, fid, n in (("adult_n6000", "r6_adult", 3), ("bank_n6000", "r6_bank", 4)):
    pass
FIG_ADULT = walkfig("r6_adult", 5, results4("adult_n6000", "r6_adult"), "Adult, 6,000 rows: wMAE of target and held-out rules per seed and their mean. The black line is the floor.",
                    ["Floor and A", "+ B", "+ C", "+ C, 20 rules"], "short")
FIG_BANK = walkfig("r6_bank", 6, results4("bank_n6000", "r6_bank"), "Bank, 6,000 rows: same layout as Figure 5.",
                   ["Floor and A", "+ B", "+ C", "+ C, 20 rules"], "short")
page("res-adult", "5 · Results", title("5.1", "Results: Adult, 6,000 rows",
     lead="UCI Adult, 6,000 real training rows, test split 9,045 rows, 3 seeds. Both C variants are scored on every rule.") + FIG_ADULT)
page("res-bank", "5 · Results", title("5.2", "Results: Bank, 6,000 rows",
     lead="UCI Bank Marketing, 6,000 real training rows, test split 9,043 rows, 3 seeds.") + FIG_BANK)
page("res-t", "5 · Results", title("5.3", "C_greedy20 against C, in numbers") + side_tables())
def _tm(d, key):
    vals = [r[key]["wMAE_all"] if isinstance(r.get(key), dict) else r[key] for r in TRIAL if r["dataset"] == d]
    return sum(vals) / len(vals)
HOWROWS = "".join(f"<tr><td class='l'><b>{NAMES[d]}</b>, {lab}</td><td>{_tm(d, 'B_wMAE_all'):.3f}</td><td class='c'>{_tm(d, 'greedy'):.3f}</td><td>{_tm(d, 'all'):.3f}</td></tr>"
                  for d, lab in (("adult", "1,000 + SMOTE"), ("bank", "1,000 + SMOTE"), ("adult_n6000", "6,000 real"), ("bank_n6000", "6,000 real")))
page("why20", "5 · Results", title("5.7", "How the 20 rules are chosen",
     lead="The 20 rules are picked by what B actually gets wrong, skipping rules already fixed by the ones picked before them. Only the training rows and B’s own samples are read.")
     + """<div class="numgrid2">
  <div class="npanel"><div class="nph">One rule at a time</div>
    <ol class="abc">
      <li><span>In B’s 30,000 rows, find the target rule furthest from its training-row target, weighted by how many rows it covers, and add it.</span></li>
      <li><span>Reweight B’s rows (raking) so the rules chosen so far match their targets.</span></li>
      <li><span>Measure every rule again under the new weights. Rules fixed as a side effect drop out; add the one still furthest off.</span></li>
      <li><span>Repeat until 20 rules are chosen. Stage C then trains on pairs built from these weights.</span></li>
    </ol></div>
  <div class="npanel"><div class="nph">Table 5 · Error left on all target rules after reweighting</div>
    <table class="bk nt"><thead><tr><th class="l">Setting</th><th>B, no weights</th><th class="c">20 rules</th><th>All rules</th></tr></thead><tbody>"""
     + HOWROWS + """</tbody></table>
    <p class="nnote">Training side only: wMAE of every target rule in B’s reweighted rows against its training-row target, mean of 3 seeds. Twenty well-chosen rules already remove most of B’s error, while leaving B’s rows less extreme than raking on every rule.</p></div>
</div>
<div class="conclude"><div><b class="sans">Closed itemsets were not used.</b> On a 500-row mining half they mostly cut rules by chance: a near-universal value such as <i>capital-gain = 0</i> happens to cover a small region.</div></div>""")

c20 = {d: P(mean(rep(d, "C20", "target"))) for d in D2}
c0 = {d: P(mean(rep(d, "C", "target"))) for d in D2}
page("summary", "6 · What we can claim", title("6", "What we can claim") + f'''<div class="claims">
  <div class="nums">
    <table>
      <thead><tr><th></th><th>C</th><th>C, 20 rules</th></tr></thead>
      <tbody>
        <tr><td class="ds">Adult</td><td class="big low">{c0["adult_n6000"]}</td><td class="big">{c20["adult_n6000"]}</td></tr>
        <tr><td class="ds">Bank</td><td class="big low">{c0["bank_n6000"]}</td><td class="big">{c20["bank_n6000"]}</td></tr>
      </tbody>
    </table>
    <p class="note">Share of B’s damage on target rules repaired, 6,000 real rows, mean of 3 seeds.</p>
  </div>
  <ul>
    <li><b>The damage is not a SMOTE artefact.</b>With 6,000 real rows B is still {ratio["adult_n6000"]:.0f}–{ratio["bank_n6000"]:.0f}× the floor and hardens {P(m("adult_n6000", "B", "hardening"))} (Adult) and {P(m("bank_n6000", "B", "hardening"))} (Bank) of soft rules.</li>
    <li><b>20 rules work better in three of four settings.</b>With 20 rules Stage C repairs {P(mean(rep("adult", "C20", "target", D1)))} and {P(mean(rep("bank", "C20", "target", D1)))} with 1,000 rows + SMOTE (C: {v1t["adult"]}, {v1t["bank"]}), and {c20["adult_n6000"]} and {c20["bank_n6000"]} with 6,000 real rows (C: {c0["adult_n6000"]}, {c0["bank_n6000"]}). At 6,000 rows on Adult it also exaggerates less ({m("adult_n6000", "C20", "exaggeration"):+.3f} against {m("adult_n6000", "C", "exaggeration"):+.3f}) and keeps more real exceptions ({m("adult_n6000", "C20", "retention"):.2f} against {m("adult_n6000", "C", "retention"):.2f}).</li>
    <li><b>Less repair than at 1,000 rows.</b>C repairs {c0["adult_n6000"]} (Adult) and {c0["bank_n6000"]} (Bank) here, against {v1t["adult"]} and {v1t["bank"]} with 1,000 rows + SMOTE.</li>
    <li><b>Held-out rules improve too, except on Bank at 1,000 rows.</b>20 rules: {P(mean(rep("adult", "C20", "heldout", D1)))}, {P(mean(rep("bank", "C20", "heldout", D1)))}, {P(mean(rep("adult_n6000", "C20", "heldout")))} and {P(mean(rep("bank_n6000", "C20", "heldout")))}; C: {P(mean(rep("adult", "C", "heldout", D1)))}, {P(mean(rep("bank", "C", "heldout", D1)))}, {P(mean(rep("adult_n6000", "C", "heldout")))} and {P(mean(rep("bank_n6000", "C", "heldout")))}.</li>
  </ul>
</div>''')

e1 = {d: rep(d, "C20", "target", D1) for d in ("adult", "bank")}
e1h = {d: rep(d, "C20", "heldout", D1) for d in ("adult", "bank")}
c1h = {d: rep(d, "C", "heldout", D1) for d in ("adult", "bank")}
page("orig-adult", "7 · Top 20 on the original setting", title("7.1", "C_greedy20 on the original setting: Adult",
     lead="UCI Adult, 1,000 real rows plus 5,000 SMOTE rows, test split 9,045 rows, 3 seeds. Every C variant reuses B and its tuned setting and is scored on every rule.")
     + walkfig("r1_adult", 3, results4("adult", "r1_adult", D1, "1,000 rows + SMOTE"), "Adult, 1,000 rows + SMOTE: wMAE of target and held-out rules per seed and their mean. The black line is the floor, the 1,000 real training rows.",
               ["Floor and A", "+ B", "+ C", "+ C, 20 rules"], "short"))
page("orig-bank", "7 · Top 20 on the original setting", title("7.2", "C_greedy20 on the original setting: Bank",
     lead="UCI Bank Marketing, 1,000 real rows plus 5,000 SMOTE rows, test split 9,043 rows, 3 seeds.")
     + walkfig("r1_bank", 4, results4("bank", "r1_bank", D1, "1,000 rows + SMOTE"), "Bank, 1,000 rows + SMOTE: same layout as Figure 3.",
               ["Floor and A", "+ B", "+ C", "+ C, 20 rules"], "short"))
page("running", "7 · Top 20 on the original setting", title("7.3", "Both settings, in numbers") + f"""<div class="numgrid2">
  <div class="npanel"><div class="nph">Table 5 · Share of B’s damage repaired, mean of 3 seeds</div>
    <table class="bk nt"><thead><tr><th class="l">Setting</th><th>C, all rules</th><th class="c">C_greedy20</th></tr></thead><tbody>
      <tr><td class="l"><b>Adult</b>, 1,000 + SMOTE</td><td>{v1t["adult"]}</td><td class="c">{P(mean(e1["adult"]))}</td></tr>
      <tr><td class="l"><b>Bank</b>, 1,000 + SMOTE</td><td>{v1t["bank"]}</td><td class="c">{P(mean(e1["bank"]))}</td></tr>
      <tr><td class="l"><b>Adult</b>, 6,000 real</td><td>{c0["adult_n6000"]}</td><td class="c">{c20["adult_n6000"]}</td></tr>
      <tr><td class="l"><b>Bank</b>, 6,000 real</td><td>{c0["bank_n6000"]}</td><td class="c">{c20["bank_n6000"]}</td></tr>
    </tbody></table>
    <p class="nnote">Target rules. Per seed at 1,000 + SMOTE, C_greedy20: Adult {", ".join(P(x) for x in e1["adult"])}; Bank {", ".join(P(x) for x in e1["bank"])}.</p></div>
  <div class="npanel"><div class="nph">Held-out rules and utility, 1,000 + SMOTE</div>
    <table class="bk nt"><thead><tr><th class="l">Measure</th><th>C</th><th class="c">C_greedy20</th></tr></thead><tbody>
      <tr><td class="l">Held-out repaired, Adult</td><td>{P(mean(c1h["adult"]))}</td><td class="c">{P(mean(e1h["adult"]))}</td></tr>
      <tr><td class="l">Held-out repaired, Bank</td><td>{P(mean(c1h["bank"]))}</td><td class="c">{P(mean(e1h["bank"]))}</td></tr>
      <tr><td class="l">Utility (mean AUROC), Adult</td><td>{m("adult", "C", "utility", D1):.3f}</td><td class="c">{m("adult", "C20", "utility", D1):.3f}</td></tr>
      <tr><td class="l">Utility (mean AUROC), Bank</td><td>{m("bank", "C", "utility", D1):.3f}</td><td class="c">{m("bank", "C20", "utility", D1):.3f}</td></tr>
    </tbody></table></div>
</div>
<div class="conclude"><div><b class="sans">Reading.</b> Fewer rules are not better on their own. With 1,000 rows + SMOTE, plain Stage C is as good on Adult and better on Bank; top 20 helps only with 6,000 real rows, where raking on every rule puts almost all the weight on a few rows. Plain Stage C stays the main method; C_greedy20 is the variant for that case.</div></div>""")

page("next", "8 · Next steps", title("8", "Next steps") + '''<ol class="next">
  <li><span><b>Settle the 20-rule version.</b> Confirm it on more seeds and datasets, and choose the number of rules from the data instead of fixing it at 20.</span></li>
  <li><span><b>Held-out rules.</b> Find why the repair does not carry over to rules Stage C never sees.</span></li>
  <li><span><b>Tuning.</b> A wider search for Stage C (learning rate, epochs, number of rules).</span></li>
  <li><span><b>More datasets.</b> Run the same audit and Stage C beyond Adult and Bank.</span></li>
</ol>''')

# ---- notes for the step-through figures
def res_notes(d, D=D2, rows="6,000"):
    M = D[d]["metrics"]
    mm = lambda k, key: mean(M[k][key])
    rc, r20 = rep(d, "C", "target", D), rep(d, "C20", "target", D)
    hc, h20 = rep(d, "C", "heldout", D), rep(d, "C20", "heldout", D)
    return {"next": "Add next model ›", "done": "All four shown", "notes": [
        f"The black line is the floor, the {rows} real training rows: target-rule wMAE {mm('floor', 'target'):.3f}. A (grey), before DPO, is at {mm('A', 'target'):.3f}.",
        f"B (orange), after ReTabSyn’s DPO, rises to {mm('B', 'target'):.3f}, {mm('B', 'target') / mm('floor', 'target'):.1f}× the floor.",
        f"C (light blue) comes down to {mm('C', 'target'):.3f}: {P(mean(rc))} of B’s damage repaired ({', '.join(P(x) for x in rc)} by seed).",
        f"C with 20 rules (blue) comes to {mm('C20', 'target'):.3f}: {P(mean(r20))} repaired ({', '.join(P(x) for x in r20)} by seed). On held-out rules: C {P(mean(hc))}, C with 20 rules {P(mean(h20))}."]}
def dmg_notes():
    f3 = lambda d, k, key: f"{m(d, k, key):.3f}"
    return {"next": "Show next measure ›", "done": "All four shown", "notes": [
        "Four measures, one at a time, with 6,000 real rows. Grey is A before DPO, orange is B after it, the black tick is real data.",
        f"Utility barely moves: {f3('adult_n6000', 'A', 'utility')} → {f3('adult_n6000', 'B', 'utility')} on Adult, {f3('bank_n6000', 'A', 'utility')} → {f3('bank_n6000', 'B', 'utility')} on Bank.",
        f"Rule error grows: {f3('adult_n6000', 'A', 'target')} → {f3('adult_n6000', 'B', 'target')} on Adult, {f3('bank_n6000', 'A', 'target')} → {f3('bank_n6000', 'B', 'target')} on Bank.",
        f"Hardening: {P(m('adult_n6000', 'B', 'hardening'))} (Adult) and {P(m('bank_n6000', 'B', 'hardening'))} (Bank) of soft rules become near-certain.",
        f"Exceptions: retention {m('adult_n6000', 'A', 'retention'):.2f} → {m('adult_n6000', 'B', 'retention'):.2f} on Adult and {m('bank_n6000', 'A', 'retention'):.2f} → {m('bank_n6000', 'B', 'retention'):.2f} on Bank."]}
NOTES = {"r6_adult": res_notes("adult_n6000"), "r6_bank": res_notes("bank_n6000"), "dmg6": dmg_notes(),
         "r1_adult": res_notes("adult", D1, "1,000"), "r1_bank": res_notes("bank", D1, "1,000")}

# ---- CSS for this deck's figures
SELS = [f'#dmg6[data-step="{st}"] .mp{k}' for st in range(1, 5) for k in range(st, 5)]
CSS = "\n".join(",".join(x + suf for x in SELS) + " {" + decl + "}" for suf, decl in (
    ("", "border-style: dashed; background: #FFFFFF;"), (" .ph", "opacity: 1;"),
    (" .mbody", "opacity: 0; transform: scale(0.97);"), (" .slide", "transform: translateX(var(--dx)); transition-delay: 0s;")))
CSS += """
.walkfig .grow { transform-box: fill-box; transform-origin: 50% 100%; transition: transform 0.75s cubic-bezier(0.2, 0.7, 0.2, 1); }
.walkfig :is(.gB, .gC, .gC20) > .fade { transition: opacity 0.4s ease 0.5s; }
"""
for fid in ("r6_adult", "r6_bank", "r1_adult", "r1_bank"):
    CSS += (f'#{fid}[data-step="1"] :is(.gB, .gC, .gC20) .grow, #{fid}[data-step="2"] :is(.gC, .gC20) .grow, #{fid}[data-step="3"] .gC20 .grow {{ transform: scaleY(0); }}\n'
            f'#{fid}[data-step="1"] :is(.gB, .gC, .gC20) > .fade, #{fid}[data-step="2"] :is(.gC, .gC20) > .fade, #{fid}[data-step="3"] .gC20 > .fade {{ opacity: 0; transition-delay: 0s; }}\n')
CSS += """
@media (prefers-reduced-motion: reduce) { .walkfig .grow, .walkfig :is(.gB, .gC, .gC20) > .fade { transition: none; } }
.numgrid2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; align-items: stretch; }
.numgrid2 .npanel { display: flex; flex-direction: column; }
.npanel { border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 14px 18px 16px; min-width: 0; background: #FFFFFF; }
.nph { font-family: var(--sans); font-size: 13.5px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700; color: var(--navy); margin-bottom: 10px; }
.numgrid2 .tbl { margin: 0; }
table.bk.nt { font-size: 17px; }
table.bk.nt thead th { background: var(--panel); padding: 10px 12px; }
table.bk.nt td { padding: 10px 12px; }
table.bk.nt td.l { white-space: normal; line-height: 1.4; }
table.bk.src td { font-size: 15.5px; vertical-align: top; }
table.bk.src tbody tr:first-child td { border-top: 2px solid var(--ink); }
table.bk.src td:first-child { width: 38%; }
.nnote { font-family: var(--sans); font-size: 14px; color: var(--muted); margin: 10px 0 0; }
.nnote.fn { border-top: 1px solid var(--hair); padding-top: 8px; }
@media (max-width: 860px) { .numgrid2 { grid-template-columns: minmax(0, 1fr); } }
.side4grid { display: grid; grid-template-columns: minmax(0, 1fr); gap: 12px; }
.side4grid .npanel { padding: 10px 16px 12px; }
.side4grid .nph { margin-bottom: 6px; }
table.bk.side4 { font-size: 15px; }
table.bk.side4 thead th { padding: 6px 10px; }
table.bk.side4 td { padding: 5px 10px; }
table.bk.side4 tr.grp td { border-top: 1px solid var(--rule); }
table.bk.side4 tr.grp td:first-child { font-weight: 700; }
"""


SETS = [("1,000 + SMOTE", D1, {"Adult": "adult", "Bank": "bank"}), ("6,000 real", D2, {"Adult": "adult_n6000", "Bank": "bank_n6000"})]
def all4_svg():
    W, H = 1664, 470
    o = [legend([("sq", LBLUE, "C"), ("sq", BLUE, "C, 20 rules"), ("dot", INK, "one seed")], gap=40)]
    y0, ph = 96, 290; base = y0 + ph
    Y = lambda v: base - v * ph
    for t in (0, 0.25, 0.5, 0.75, 1.0):
        o.append(L(64, Y(t), W, Y(t), GRID, 1.5)); o.append(T(50, Y(t) + 7, f"{int(t * 100)}%", 20, MUTED, "end"))
    bw = 70
    for pi, ds in enumerate(("Adult", "Bank")):
        x0, pw = 80 + pi * 824, 760
        o.append(T(x0, 74, ds + ": share of B’s damage repaired, target rules", 24, INK, weight=700))
        for gi, (lab, D, names) in enumerate(SETS):
            d = names[ds]
            cx = x0 + pw / 4 * (2 * gi + 1)
            for j, k in enumerate(("C", "C20")):
                vals = rep(d, k, "target", D); mv = mean(vals)
                x = cx - bw - 6 + j * (bw + 12)
                o.append(bar(x, base, Y(max(mv, 0)), bw, FILL[k]))
                for si, v in enumerate(vals):
                    o.append(C(x + bw / 2 + (si - 1) * 16, Y(v), 5.5, INK, "#FFFFFF"))
                o.append(T(x + bw / 2, Y(max(vals + [mv])) - 14, P(mv), 22, INK, "middle", 700))
            o.append(T(cx, base + 34, lab, 22, INK, "middle", 700))
        o.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    return f'<svg role="img" aria-label="Damage repaired by C with all rules and with 20 rules in all four settings" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'

def all4_table():
    rows = ""
    for ds in ("Adult", "Bank"):
        for lab, D, names in SETS:
            d = names[ds]
            rows += (f"<tr><td class='l'><b>{ds}</b></td><td class='l'>{lab}</td>"
                     f"<td>{P(mean(rep(d, 'C', 'target', D)))}</td><td class='c'>{P(mean(rep(d, 'C20', 'target', D)))}</td>"
                     f"<td>{P(mean(rep(d, 'C', 'heldout', D)))}</td><td class='c'>{P(mean(rep(d, 'C20', 'heldout', D)))}</td></tr>")
    return ("<div class='tbl'><table class='bk nt'><thead><tr><th class='l'>Dataset</th><th class='l'>Training data</th>"
            "<th>Target: C</th><th class='c'>Target: 20 rules</th><th>Held-out: C</th><th class='c'>Held-out: 20 rules</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></div>")

def side4_table(ds):
    rows = ""
    for lab, D, names in SETS:
        d = names[ds]
        for k, nm in (("floor", "real rows (floor)"), ("B", "B"), ("C", "C"), ("C20", "C, 20 rules")):
            M = D[d]["metrics"][k]
            g = lambda key: mean(M[key])
            rt = "–" if k in ("floor", "B") else P(mean(rep(d, k, "target", D)))
            rh = "–" if k in ("floor", "B") else P(mean(rep(d, k, "heldout", D)))
            cls = " class='c'" if k == "C20" else ""
            first = f"<td class='l' rowspan='1'>{lab if k == 'floor' else ''}</td>"
            grp = " class='grp'" if k == "floor" else ""
            rows += (f"<tr{grp}>{first}<td class='l'>{nm}</td><td{cls}>{rt}</td><td{cls}>{rh}</td>"
                     f"<td{cls}>{g('exaggeration'):+.3f}</td><td{cls}>{g('retention'):.2f}</td><td{cls}>{round(g('hardening') * 100)}%</td><td{cls}>{g('utility'):.3f}</td></tr>")
    return (f"<div class='npanel'><div class='nph'>{ds}</div><div class='tbl'><table class='bk nt side4'><thead><tr><th class='l'>Training data</th><th class='l'>Table</th>"
            "<th>Target repaired</th><th>Held-out repaired</th><th>Exaggeration</th><th>Exception retention</th><th>Hardening</th><th>Utility</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></div></div>")

page("all4", "5 · Results", title("5.5", "All four settings side by side",
     lead="Stage C with all target rules or with 20 rules, crossed with training data (1,000 rows + SMOTE, or 6,000 real rows). Means of 3 seeds; dots are single seeds.")
     + '<figure class="fig wide short"><div class="sx">' + all4_svg() + '</div><figcaption><b>Figure 7.</b> Share of B’s damage on target rules repaired by Stage C, in each of the four settings.</figcaption></figure>'
     + all4_table()
     + f'<p class="nnote fn">Also tried: the 20 target rules with the highest leverage. They repaired {P(LEV["adult"])}, {P(LEV["bank"])}, {P(LEV["adult_n6000"])} and {P(LEV["bank_n6000"])} in the same four settings (Adult and Bank at 1,000 + SMOTE, then at 6,000 real rows), behind our 20 rules in three of them, so they were dropped.</p>')
page("side4", "5 · Results", title("5.6", "Side effects in all four settings",
     lead="Means of 3 seeds. Good values: exaggeration 0, exception retention 1.0, hardening 0%, utility high.")
     + '<div class="side4grid">' + side4_table("Adult") + side4_table("Bank") + "</div>")

ORDER = ["title", "recap", "change", "sources", "audit", "orig-adult", "orig-bank", "res-adult", "res-bank", "all4", "side4", "summary", "next"]
RETITLE = {"orig-adult": ("5.1", "Results: Adult, 1,000 rows + SMOTE"), "orig-bank": ("5.2", "Results: Bank, 1,000 rows + SMOTE"),
           "res-adult": ("5.3", "Results: Adult, 6,000 real rows"), "res-bank": ("5.4", "Results: Bank, 6,000 real rows"),
           "why20": ("5.7", "How the 20 rules are chosen"), "summary": ("6", "What we can claim"), "next": ("7", "Next steps")}
LABELS = {"orig-adult": "5 · Results", "orig-bank": "5 · Results", "summary": "6 · What we can claim", "next": "7 · Next steps"}
byid = {p[0]: p for p in pages}
newpages = []
for pid in ORDER:
    _pid, label, body, cls = byid[pid]
    if pid in RETITLE:
        n_, t_ = RETITLE[pid]
        body = re.sub(r'<h2><span class="n">[^<]*</span>[^<]*</h2>', f'<h2><span class="n">{n_}</span>{t_}</h2>', body, count=1)
    newpages.append((pid, LABELS.get(pid, label), body, cls))
pages = newpages

N = len(pages)
RUN = "Calibrating ReTabSyn’s association rules · Progress review"
body = []
for i, (pid, label, b, cls) in enumerate(pages, 1):
    head = "" if pid == "title" else f'<div class="run"><span>{RUN}</span><span>{label}</span></div>'
    foot = "" if pid == "title" else f'<div class="pfoot">{i} / {N}</div>'
    body.append(f'<div class="frame"><article class="page {cls}" id="{pid}" data-label="{label}">{head}<div class="pcontent"><div class="inner">{b}</div></div>{foot}</article></div>')

PARTS = json.load(open(SP + "/slides_gen/parts.json"))
tpl = open(SP + "/slides_gen/page2_template.html").read()
out = (tpl.replace("{{HEAD}}", PARTS["head"]).replace("{{PAGES}}", "\n".join(body))
          .replace("{{WALK_NOTES}}", json.dumps(NOTES, ensure_ascii=False)).replace("{{DMG_HIDE}}", CSS))
out = out.replace('<button type="button" id="fab-pipe">Pipeline</button>', '<button type="button" id="fab-pipe">Pipeline</button>'.replace("Pipeline</button>", "What changed</button>"))
out = out.replace('document.getElementById("fab-pipe").addEventListener("click", () => jump(document.getElementById("pipeline"), currentPage()));',
                  'document.getElementById("fab-pipe").addEventListener("click", () => jump(document.getElementById("change"), currentPage()));')
assert "{{" not in out
out = out.replace("<title>ReTabSyn Rule Calibration</title>", "<title>ReTabSyn Rule Calibration II</title>")
open(SP + "/deck/retabsyn_v2_review.html", "w").write(out)
print(N, "pages", len(out))
