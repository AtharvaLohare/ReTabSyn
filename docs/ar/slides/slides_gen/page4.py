"""Deck 3: the project presentation to the professor (outline: docs/ar/slides/OUTLINE_v3.md).

Same design system as decks 1 and 2 (page2_template.html, gen3.py helpers, parts.json); numbers from
deck/data_v3.json (collect_v3.py, ACTUAL runs). Only two step-through figures (5.1 and 8.1) so the
deck converts to slides cleanly; open the file with "#static" to show every figure in its final state.
Build: conda run -n retabsyn_ar python docs/ar/slides/slides_gen/page4.py
"""
import json, re, math as pymath
SP = "/u/student/2023/es23btech11010/ReTabSyn/docs/ar/slides"
REPO = "/u/student/2023/es23btech11010/ReTabSyn"
G = {}
exec(open(SP + "/slides_gen/page.py").read().split('ra, rh_a, rb, rh_b = rep_("adult", "target")')[0], G)
FF = G["F"]
T, L, R, C, PL, marker = G["T"], G["L"], G["R"], G["C"], G["PL"], G["marker"]
bar, legend, esc = FF["bar"], FF["legend"], FF["esc"]
INK, BODY, MUTED, GRID, RULE = FF["INK"], FF["BODY"], FF["MUTED"], FF["GRID"], FF["RULE"]
BLUE, BLUE_T, ORANGE, AGREY = FF["BLUE"], FF["BLUE_T"], FF["ORANGE"], FF["AGREY"]
LBLUE, OA = "#8EADD8", "#9AA0A8"
PARTS = json.load(open(SP + "/slides_gen/parts.json"))
V3 = json.load(open(SP + "/deck/data_v3.json"))
IDS = [s["id"] for s in V3["settings"]]
NAME = {s["id"]: s["name"] for s in V3["settings"]}
TRAIN = {s["id"]: s["train"] for s in V3["settings"]}
MET, FACT, D3REP = V3["metrics"], V3["facts"], V3["d3_repeat"]
FILL = {"A": AGREY, "B": ORANGE, "C": LBLUE, "C20": BLUE}
LEG4 = [("line", INK, "real training rows (floor)"), ("sq", AGREY, "A"), ("sq", ORANGE, "B"), ("sq", LBLUE, "C"), ("sq", BLUE, "C, 20 rules")]
mean = lambda a: sum(a) / len(a)
def P(v): return f"{round(v * 100)}%".replace("-", "−")
def S(v, nd=3): return f"{v:+.{nd}f}".replace("-", "−")
def m(d, k, key): return mean(MET[d][k][key])
def rep(d, k, g): M = MET[d]; return [(M["B"][g][s] - M[k][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]
def rng(vals, f=P):
    lo, hi = f(min(vals)), f(max(vals))
    if lo == hi: return lo
    if lo.startswith("−"): return f"{lo} to {hi}"
    if lo.endswith("%") and hi.endswith("%"): return f"{lo[:-1]}–{hi}"
    return f"{lo}–{hi}"
def seeds(vals): return " / ".join(str(round(x * 100)).replace("-", "−") for x in vals)
WITH_C = [d for d in IDS if MET[d]["C20"] and MET[d]["C"]]
GOOD = [d for d in WITH_C if mean(rep(d, "C20", "target")) > 0]
ratio = {d: m(d, "B", "target") / m(d, "floor", "target") for d in IDS}
c20t = {d: mean(rep(d, "C20", "target")) for d in WITH_C}
c0t = {d: mean(rep(d, "C", "target")) for d in WITH_C}
c20h = {d: mean(rep(d, "C20", "heldout")) for d in WITH_C}
c0h = {d: mean(rep(d, "C", "heldout")) for d in WITH_C}
ug = {d: m(d, "B", "utility") - m(d, "A", "utility") for d in IDS}
gain3 = [d for d in IDS if ug[d] > 0.01]
nt = {d: MET[d]["B"]["n_target"] for d in IDS}
MUSH = "mushroom"
pstat = {}
for d in WITH_C:
    for st in ("C", "C_greedy20"):
        v = [json.load(open(f"{REPO}/runs/{d}/phase2/s{s}/{st}/pair_stats.json")) for s in range(3)]
        pstat[(d, st)] = {"ess": [x["joint"]["ess_fraction"] for x in v], "capped": [x["joint"]["n_capped"] for x in v],
                          "pairs": [x["joint"]["n_pairs"] for x in v], "raked": [x["rake"]["n_rules"] for x in v]}
others_cap = max(max(pstat[(d, "C_greedy20")]["capped"]) for d in WITH_C if d != MUSH)
FIGN = [0]
def fignum(): FIGN[0] += 1; return FIGN[0]
TABN = [0]
def tabnum(): TABN[0] += 1; return TABN[0]

# ---------------------------------------------------------------- figures
def boxes_svg(spec, arrows, W, H, label, legend_items=None, defs="", fs=(23, 20, 25)):
    """Box diagram in the style of page3.changed_svg: spec = (x, y, w, h, name, lines, kind)."""
    o = []
    for x, y, w, h, name, lines, kind in spec:
        if kind == "orig": o.append(R(x, y, w, h, "#FFFFFF", "#B9BFC7", 1.5, 10))
        elif kind == "hero": o.append(R(x, y, w, h, BLUE, BLUE, 1.5, 10))
        elif kind == "light": o.append(R(x, y, w, h, "#E3EBF6", LBLUE, 1.5, 10))
        elif kind == "test": o.append(R(x, y, w, h, "#F6EBE4", ORANGE, 1.5, 10))
        else: o.append(R(x, y, w, h, BLUE_T, BLUE, 2, 10))
        hero, cx = kind == "hero", x + w / 2
        if lines:
            o.append(T(cx, y + 38, name, fs[0], "#FFFFFF" if hero else INK, "middle", 700))
            for j, l in enumerate(lines): o.append(T(cx, y + 40 + fs[2] + 6 + j * fs[2], l, fs[1], "#D6E2F3" if hero else BODY, "middle"))
        else:
            o.append(T(cx, y + h / 2 + 9, name, fs[0], "#FFFFFF" if hero else INK, "middle", 700))
    o += arrows
    if legend_items:
        ly = H - 14
        lx = 0
        for kind, lab in legend_items:
            if kind == "new": o.append(R(lx, ly - 14, 22, 18, BLUE_T, BLUE, 2, 4))
            else: o.append(R(lx, ly - 14, 22, 18, "#FFFFFF", "#B9BFC7", 1.5, 4))
            o.append(T(lx + 32, ly, lab, 22, BODY)); lx += 32 + len(lab) * 11.5 + 40
    return f'<svg role="img" aria-label="{esc(label)}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{"".join(o)}</svg>'

def retabsyn_svg():
    y, h, w, g = 30, 150, 290, 44
    xs = [i * (w + g) for i in range(5)]
    spec = [(xs[0], y, w, h, "Training rows", ["1,000 real rows", "+ 5,000 SMOTE rows"], "orig"),
            (xs[1], y, w, h, "A · GReaT", ["GPT-2 fine-tuned on", "rows written as text"], "orig"),
            (xs[2], y, w, h, "B · ReTabSyn DPO", ["Type I: label replaced", "Type II: a column changed"], "orig"),
            (xs[3], y, w, h, "Synthetic table", ["10,000 rows", "per model and seed"], "orig"),
            (xs[4], y, w, h, "Judged by", ["AUROC of classifiers", "trained on the table"], "test")]
    ar = [L(xs[i] + w + 2, y + h / 2, xs[i + 1] - 4, y + h / 2, OA, 1.75, "rs-a") for i in range(4)]
    ar.append(R(xs[1] + 14, y + 12, 26, 5, AGREY, rx=2.5)); ar.append(R(xs[2] + 14, y + 12, 26, 5, ORANGE, rx=2.5))
    ar.append(T(xs[2] + w / 2, y + h + 42, "pairs: the real row is preferred over its edited copy", 22, MUTED, "middle"))
    return boxes_svg(spec, ar, 1664, 236, "ReTabSyn: GReaT, then a DPO stage, judged by classifier AUROC", defs=marker("rs-a", OA), fs=(27, 23, 29))

def pipeline_svg():
    spec = [(250, 10, 640, 100, "Rule mining", ["the M rules and their targets, from the training rows"], "new"),
            (0, 200, 210, 120, "Training rows", ["1,000 + SMOTE,", "or 6,000 real"], "orig"),
            (250, 200, 210, 120, "A · GReaT", ["unchanged"], "orig"),
            (500, 200, 240, 120, "B · ReTabSyn", ["DPO, unchanged"], "orig"),
            (790, 186, 250, 62, "C, 20 rules", [], "hero"),
            (790, 262, 250, 62, "C, all M rules", [], "light"),
            (1100, 186, 300, 148, "Audit", ["every table and the", "real rows, every rule,", "on the test split"], "new"),
            (1440, 200, 224, 120, "Test split", ["20% of the data,", "read only here"], "test")]
    a = [L(210, 260, 248, 260, OA, 1.75, "pp-a"), L(460, 260, 498, 260, OA, 1.75, "pp-a"),
         f'<path d="M740,255 H758 V217 H788 M758,255 V293 H788" fill="none" stroke="{OA}" stroke-width="1.75"/>',
         L(770, 217, 788, 217, OA, 1.75, "pp-a"), L(770, 293, 788, 293, OA, 1.75, "pp-a"),
         f'<path d="M1040,217 H1070 V255 M1040,293 H1070 V255" fill="none" stroke="{OA}" stroke-width="1.75"/>', L(1070, 255, 1098, 255, OA, 1.75, "pp-a"),
         L(1440, 260, 1402, 260, ORANGE, 1.75, "pp-o"),
         f'<path d="M105,200 V58 H248" fill="none" stroke="{BLUE}" stroke-width="1.75" marker-end="url(#pp-b)"/>',
         f'<path d="M890,70 H915 V184" fill="none" stroke="{BLUE}" stroke-width="1.75" marker-end="url(#pp-b)"/>', T(927, 146, "targets", 22, BLUE),
         f'<path d="M890,40 H1250 V184" fill="none" stroke="{BLUE}" stroke-width="1.75" marker-end="url(#pp-b)"/>', T(1262, 146, "rules", 22, BLUE),
         T(620, 362, "B writes 30,000 rows for Stage C", 22, MUTED, "middle")]
    return boxes_svg(spec, a, 1664, 420, "Our pipeline: rule mining, Stage C and the audit added to the generator",
                     [("new", "added in this work"), ("orig", "the generator (A, B), unchanged")], marker("pp-a", OA) + marker("pp-b", BLUE) + marker("pp-o", ORANGE), fs=(26, 22, 27))

DSPEC = [("utility", "Utility", "AUROC, higher is better", (0.6, 1.0), [0.6, 0.8, 1.0], lambda v: f"{v:.2f}", lambda v: f"{v:.3f}"),
         ("target", "Rule error", "wMAE, lower is better", (0, 0.22), [0, 0.1, 0.2], lambda v: f"{v:.1f}", lambda v: f"{v:.3f}"),
         ("hardening", "Hardening", "lower is better", (0, 0.5), [0, 0.25, 0.5], lambda v: f"{round(v * 100)}%", lambda v: f"{round(v * 100)}%"),
         ("retention", "Exceptions kept", "1.0 is right", (0, 1.2), [0, 0.5, 1.0], lambda v: f"{v:.1f}", lambda v: f"{v:.2f}")]
def dmg8_svg(fid):
    W, top, rowH = 1664, 100, 50
    H = top + len(IDS) * rowH + 46
    lw, cw = 206, (1664 - 206) / 4
    o = [legend([("dot", AGREY, "A: before DPO"), ("dot", ORANGE, "B: ReTabSyn DPO"), ("tick", INK, "real training rows")], gap=34),
         T(1664, 24, "means of 3 seeds", 20, MUTED, "end")]
    for i, d in enumerate(IDS):
        y = top + 26 + i * rowH
        o.append(T(0, y + 8, NAME[d], 24, INK, weight=700))
        if i == 6: o.append(L(0, y - rowH / 2, 1664, y - rowH / 2, RULE, 1.5))
    for k, (key, name, good, dom, ticks, tf, vf) in enumerate(DSPEC):
        ox = lw + k * cw
        x0, x1 = ox + 14, ox + cw - 96
        X = lambda v: x0 + (min(max(v, dom[0]), dom[1]) - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
        o.append(T(ox + 14, 64, name, 25, INK, weight=700)); o.append(T(ox + 14, 88, good, 19, MUTED))
        for t in ticks:
            o.append(L(X(t), top + 4, X(t), H - 42, GRID, 1.5)); o.append(T(X(t), H - 14, tf(t), 19, MUTED, "middle"))
        for i, d in enumerate(IDS):
            y = top + 26 + i * rowH
            a, b, r = m(d, "A", key), m(d, "B", key), m(d, "floor", key)
            o.append(L(X(r), y - 15, X(r), y + 15, INK, 3.5))
            o.append(C(X(a), y, 9, AGREY, "#FFFFFF"))
            o.append(f'<g class="bm m{k + 1}"><g class="fade">{L(X(a), y, X(b), y, "#D3D7DC", 3.5, cap="round")}{T(x1 + 12, y + 8, vf(b), 21, INK, weight=700)}</g>'
                     f'<circle class="slide" style="--dx:{X(a) - X(b):.1f}px" cx="{X(b):.1f}" cy="{y}" r="9" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="2.5"/></g>')
    return f'<svg id="{fid}" data-step="1" role="img" aria-label="Four measures, A against B, on all eight settings" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'

def util_svg():
    W, top, rowH = 1664, 60, 50
    H = top + len(IDS) * rowH + 42
    x0, x1, dom = 200, 1060, (0.6, 1.0)
    X = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
    o = [legend([("dot", AGREY, "A: before DPO"), ("dot", ORANGE, "B: ReTabSyn DPO")], gap=34), T(1664, 24, "mean AUROC, 3 seeds", 20, MUTED, "end")]
    for t in (0.6, 0.7, 0.8, 0.9, 1.0):
        o.append(L(X(t), top, X(t), H - 36, GRID, 1.5)); o.append(T(X(t), H - 10, f"{t:.1f}", 19, MUTED, "middle"))
    for i, d in enumerate(IDS):
        y = top + 22 + i * rowH
        a, b = m(d, "A", "utility"), m(d, "B", "utility")
        o.append(T(0, y + 8, NAME[d], 24, INK, weight=700))
        o.append(L(X(a), y, X(b), y, "#D3D7DC", 3.5, cap="round")); o.append(C(X(a), y, 9, AGREY, "#FFFFFF")); o.append(C(X(b), y, 9, ORANGE, "#FFFFFF"))
        g = b - a
        o.append(T(1100, y + 8, f"{a:.3f} → {b:.3f}", 23, BODY))
        o.append(T(1330, y + 8, S(g), 24, BLUE if g > 0.01 else (ORANGE if g < -0.01 else MUTED), weight=700))
        o.append(T(1430, y + 8, "gain above 0.01" if g > 0.01 else ("loss above 0.01" if g < -0.01 else "within ±0.01"), 20, MUTED))
    return f'<svg role="img" aria-label="Utility of A and B on all eight settings" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'

def rules_svg(keys):
    items = [("", {**e, "C": e["C20"]}) for e in V3["examples_adult_s0"]]
    s = G["strip_size"](FF["rule_dots"](items, keys))
    return s.replace("C: calibration DPO", "C, 20 rules")

def results4(d, fid, walk=False):
    W, H = 1664, 540
    M = MET[d]
    ks = ("A", "B", "C", "C20")
    allv = [v for k in ("floor",) + ks for g in ("target", "heldout") for v in M[k][g]]
    ymax = -(-max(allv) * 1.12 // 0.05) * 0.05
    y0, ph = 150, 316; base = y0 + ph
    Y = lambda v: base - v / ymax * ph
    pw, bw, gap = 760, 30, 4; gw = pw / 4
    parts, top = [legend(LEG4, gap=26)], []
    groups, fades = {k: [] for k in ks}, {k: [] for k in ("B", "C", "C20")}
    t = 0.0
    while t <= ymax + 1e-9:
        parts.append(L(64, Y(t), W, Y(t), GRID, 1.5)); parts.append(T(50, Y(t) + 7, f"{t:.2f}", 20, MUTED, "end")); t += 0.05
    for pi, (g, head) in enumerate((("target", "Target rules"), ("heldout", "Held-out rules"))):
        x0 = 80 + pi * (pw + 64)
        rc, r20 = rep(d, "C", g), rep(d, "C20", g)
        parts.append(T(x0, 84, head, 26, INK, weight=700))
        fades["C20"].append(T(x0, 116, f"C, 20 rules repairs {P(mean(r20))} of B’s damage", 22, INK, weight=700))
        fades["C"].append(T(x0 + 470, 116, f"C: {P(mean(rc))}", 22, MUTED))
        parts.append(L(x0 + gw * 3, y0 - 10, x0 + gw * 3, base, RULE, 1.5))
        for gi in range(4):
            cx = x0 + gw * (gi + 0.5); bx0 = cx - (4 * bw + 3 * gap) / 2
            v = {k: (mean(M[k][g]) if gi == 3 else M[k][g][gi]) for k in ("floor",) + ks}
            for j, k in enumerate(ks):
                x = bx0 + j * (bw + gap)
                groups[k].append(bar(x, base, Y(v[k]), bw, FILL[k]))
                if gi == 3 and k in ("B", "C20"):
                    fades[k].append(T(x + bw / 2, Y(v[k]) - 10, f"{v[k]:.3f}", 19, INK, "middle", 700))
            top.append(L(bx0 - 8, Y(v["floor"]), bx0 + 4 * bw + 3 * gap + 8, Y(v["floor"]), INK, 3))
            top.append(T(cx, base + 34, "Mean" if gi == 3 else f"Seed {gi}", 22, INK if gi == 3 else BODY, "middle", 700 if gi == 3 else 400))
        top.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    grow = (lambda p: p.replace("<path ", '<path class="grow" ', 1)) if walk else (lambda p: p)
    gg = "".join(f'<g class="g{k}">{"".join(grow(b) for b in groups[k])}<g class="fade">{"".join(fades.get(k, []))}</g></g>' for k in ks)
    return (f'<svg id="{fid}" data-step="{1 if walk else 4}" role="img" aria-label="{NAME[d]}: rule wMAE for A, B, C and C with 20 rules" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            + "".join(parts) + gg + "".join(top) + "</svg>")

def allset_svg():
    W, H = 1664, 400
    vals = [v for d in WITH_C for k in ("C", "C20") for v in rep(d, k, "target")]
    lo = pymath.floor(min(min(vals), 0) / 0.25) * 0.25; hi = 1.0
    y0, ph = 64, 246
    Y = lambda v: y0 + (hi - v) / (hi - lo) * ph
    o = [legend([("sq", LBLUE, "C, all target rules"), ("sq", BLUE, "C, 20 rules"), ("dot", INK, "one seed")], gap=40)]
    t = lo
    while t <= hi + 1e-9:
        o.append(L(64, Y(t), W, Y(t), INK if abs(t) < 1e-9 else GRID, 2 if abs(t) < 1e-9 else 1.5))
        o.append(T(50, Y(t) + 7, P(t), 21, MUTED, "end")); t += 0.25
    gw = (W - 80) / len(WITH_C); bw = 54
    for gi, d in enumerate(WITH_C):
        cx = 80 + gw * (gi + 0.5)
        if gi == 6: o.append(L(80 + gw * gi, y0 - 10, 80 + gw * gi, Y(lo) + 60, RULE, 1.5))
        for j, k in enumerate(("C", "C20")):
            vs = rep(d, k, "target"); mv = mean(vs)
            x = cx - bw - 4 + j * (bw + 8)
            o.append(bar(x, Y(0), Y(mv), bw, FILL[k]) if mv >= 0 else R(x, Y(0), bw, Y(mv) - Y(0), FILL[k]))
            for si, v in enumerate(vs): o.append(C(x + bw / 2 + (si - 1) * 13, Y(v), 5, INK, "#FFFFFF"))
            ty = Y(max(vs + [mv, 0])) - 12
            o.append(T(x + bw / 2, ty, P(mv), 22, INK if k == "C20" else MUTED, "middle", 700))
        o.append(T(cx, Y(lo) + 32, NAME[d], 23, INK, "middle", 700)); o.append(T(cx, Y(lo) + 58, TRAIN[d], 19, MUTED, "middle"))
    return f'<svg role="img" aria-label="Share of B’s damage repaired by C and by C with 20 rules, every setting" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'

def fig(inner, caption, cls="wide"):
    return f'<figure class="fig {cls}"><div class="sx">{inner}</div><figcaption><b>Figure {fignum()}.</b> {caption}</figcaption></figure>'
def walkfig(fid, inner, caption, labels, cls="", pre=""):
    btns = "".join(f'<button type="button" data-step="{i + 1}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>' for i, lab in enumerate(labels))
    return (f'<figure class="fig wide walkfig {cls}" data-walk="{fid}" tabindex="0" aria-label="Step-through figure">'
            f'<div class="walk"><div class="steps" role="group" aria-label="Steps">{btns}</div>'
            f'<button type="button" class="nav-btn prev">‹ Back</button><button type="button" class="nav-btn primary next">Next ›</button><span class="stepcount"></span></div>'
            f'<p class="stepnote"></p>{pre}<div class="sx">{inner}</div><figcaption><b>Figure {fignum()}.</b> {caption}</figcaption></figure>')

# ---------------------------------------------------------------- maths (MathML, as in deck 1's definitions)
def mi(x): return f"<mi>{x}</mi>"
def mo(x): return f"<mo>{x}</mo>"
def mn(x): return f"<mn>{x}</mn>"
def sub(a, b): return f"<msub>{a}{b}</msub>"
def sup(a, b): return f"<msup>{a}{b}</msup>"
def row(*xs): return "<mrow>" + "".join(xs) + "</mrow>"
def frac(a, b): return f"<mfrac>{a}{b}</mfrac>"
def math(*xs): return '<math display="block">' + row(*xs) + "</math>"
def txt(x): return "<mtext>" + (x[:len(x) - len(x.lstrip())].replace(" ", "&#160;") + x.strip() + x[len(x.rstrip()):].replace(" ", "&#160;")) + "</mtext>"
def gk(x): return f'<mi mathvariant="normal">{x}</mi>'
PI, PIREF, SIG, BETA, LAM = gk("π"), sub(gk("π"), txt("ref")), gk("σ"), gk("β"), gk("λ")
YP, YM = sup(mi("y"), mo("+")), sup(mi("y"), mo("−"))
def lg(*xs): return row(mi("log"), *xs)
def paren(*xs): return row('<mo stretchy="false">(</mo>', *xs, '<mo stretchy="false">)</mo>')
def brack(*xs): return row('<mo stretchy="false">[</mo>', *xs, '<mo stretchy="false">]</mo>')
CHAT_K = sub(row('<mover accent="true"><mi>c</mi><mo>^</mo></mover>'), mi("k"))
TK = sub(mi("t"), mi("k"))
MM = row(brack(lg(PI, paren(YP)), mo("−"), lg(PIREF, paren(YP))), mo("−"), brack(lg(PI, paren(YM)), mo("−"), lg(PIREF, paren(YM))))
DPOP = row(mo("+"), LAM, mo("·"), mi("max"), paren(mn("0"), mo(","), lg(PIREF, paren(YP)), mo("−"), lg(PI, paren(YP))))

def mspace(): return '<mspace width="0.6em"></mspace>'
def defbox(head, tag, mathml, plain, ex=None):
    e = f'<p class="ex">{ex}</p>' if ex else ""
    return (f'<div class="def"><div class="hd"><b>{head}</b><span class="good">{tag}</span></div>'
            f'<div class="mathbox">{mathml}</div><p>{plain}</p>{e}</div>')

M74 = [
    defbox("1 · GReaT (A): language-model log loss", "stage A",
           math(sub(mi("L"), mi("A")), mo("="), mo("−"), row("<munder><mo>∑</mo><mi>t</mi></munder>"), lg(PI, paren(sub(mi("s"), mi("t")), mo("|"), sub(mi("s"), row(mo("&lt;"), mi("t")))))),
           "Next-token cross-entropy on rows written as text, <i>s</i> = “age is 39, sex is Male, …”, with the columns in a random order each time (Borisov et al., ICLR 2023)."),
    defbox("2 · RL fine-tuning and its best answer", "objective",
           math(row('<munder><mi>max</mi><mi mathvariant="normal">π</mi></munder>'), sub(mi("E"), row(mi("x"), mo("∼"), PI)), brack(mi("R"), paren(mi("x"))), mo("−"), BETA, mo("·"), txt("KL"), paren(PI, mo("‖"), PIREF),
                mo("⇒"), sup(PI, mo("*")), paren(mi("x")), mo("="), frac(row(PIREF, paren(mi("x")), mo("·"), mi("exp"), paren(mi("R"), paren(mi("x")), mo("/"), BETA)), mi("Z"))),
           "Earn reward <i>R</i> while staying close to the starting model. The best answer is the start, tilted by the reward."),
    defbox("3 · DPO: the same objective, from pairs", "DPO",
           math(mi("m"), mo("="), MM) + math(sub(mi("L"), txt("DPO")), mo("="), mo("−"), lg(SIG, paren(BETA, mo("·"), mi("m")))),
           "A log loss saying “the chosen row <i>y</i><sup>+</sup> beats the rejected row <i>y</i><sup>−</sup>”, measured against the reference. No reward model is needed (Rafailov et al., NeurIPS 2023)."),
    defbox("4 · ReTabSyn’s loss (DPO-Positive)", "stage B",
           math(sub(mi("L"), mi("B")), mo("="), mo("−"), lg(SIG, paren(BETA, mo("·"), mi("m")))) + math(DPOP),
           "Plus a penalty whenever the chosen row becomes less likely than under the reference. β = 0.1, λ = 0.1, reference = A. Pairs: Type I (label replaced), Type II (a correlated column changed)."),
]
SUMA = lambda cond: row(f"<munder><mo>∑</mo>{cond}</munder>", sub(mi("w"), mi("i")))
M75 = [
    defbox("1 · A rule’s confidence in B’s weighted rows", "measure",
           math(CHAT_K, paren(mi("w")), mo("="), frac(SUMA(row(mi("i"), mo(":"), sub(mi("A"), mi("k")), mo(","), sub(mi("b"), mi("k")))), SUMA(row(mi("i"), mo(":"), sub(mi("A"), mi("k")))))),
           "Among B’s rows that match the rule’s left side, the weighted share that also has its right side."),
    defbox("2 · Rescale the two sides of the rule", "update",
           math(sub(mi("w"), mi("i")), mo("←"), sub(mi("w"), mi("i")), mo("·"), frac(TK, CHAT_K), txt("&#8195;if row has "), sub(mi("b"), mi("k")))
           + math(sub(mi("w"), mi("i")), mo("←"), sub(mi("w"), mi("i")), mo("·"), frac(row(mn("1"), mo("−"), TK), row(mn("1"), mo("−"), CHAT_K)), txt("&#8195;if not")),
           "Only rows in the rule’s region change; the region keeps its total weight and now holds the rule at its target."),
    defbox("3 · Repeat over every rule", "stop",
           math(txt("repeat for all "), mi("k"), txt(" until "), row("<munder><mi>max</mi><mi>k</mi></munder>"), mo("|"), CHAT_K, mo("−"), TK, mo("|"), mo("&lt;"), sup(mn("10"), mn("−4")), txt("  (at most 200 sweeps)")),
           "Iterative proportional fitting (Deming and Stephan, 1940). A rule whose region has no rows with, or none without, its right side is “stuck”: raking cannot create rows B never wrote."),
]
DLW = row(mo("|"), lg(sub(mi("w"), mi("i"))), mo("−"), lg(sub(mi("w"), mi("j"))), mo("|"))
M76 = [
    defbox("1 · Pairs of B’s own rows", "pairs",
           math(txt("rows "), mi("i"), mo(","), mi("j"), txt(" of B’s pool share the first value")) + math(YP, mo("="), txt("the heavier row"), mo(","), mspace(), YM, mo("="), txt("the lighter")),
           "Both rows start with the sampler’s prompt (for example “age is 37,”), so the model learns which whole row to write. 12,000 pairs per seed."),
    defbox("2 · The soft label", "how much",
           math(mi("q"), mo("="), SIG, paren(BETA, mo("·"), mi("min"), paren(DLW, mo(","), mn("3")))),
           "How strongly the heavier row is preferred: 0.5 for equal weights, close to 1 for very different ones."),
    defbox("3 · Our loss: a log loss on q, plus ReTabSyn’s penalty", "Stage C",
           math(sub(mi("L"), mi("C")), mo("="), mo("−"), mi("q"), lg(SIG, paren(BETA, mi("m"))), mo("−"), paren(mn("1"), mo("−"), mi("q")), lg(SIG, paren(mo("−"), BETA, mi("m")))) + math(DPOP),
           "Binary cross-entropy between <i>q</i> and the model’s preference σ(β<i>m</i>). Reference = frozen B, β = 1, λ = 0.1. With <i>q</i> = 1 it is exactly ReTabSyn’s loss."),
    defbox("4 · Where it lands", "result",
           math(SIG, paren(BETA, sup(mi("m"), mo("*"))), mo("="), mi("q"), mspace(), mo("⇒"), mspace(), sub(PI, mi("C")), paren(mi("x")), mo("∝"), sub(PI, mi("B")), paren(mi("x")), mo("·"), mi("w"), paren(mi("x"))),
           "C writes B’s rows in proportion to their weights, which is the corrected table. It is formula 2 of 7.4 with <i>R</i> = log <i>w</i> and β = 1."),
]

# ---------------------------------------------------------------- pages
pages = []
def page(pid, label, body, cls=""): pages.append((pid, label, body, cls))
def title(n, text, lead=None, extra=""):
    b = f'<div class="tbtns">{extra}</div>' if extra else ""
    l = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="ptitle"><h2><span class="n">{n}</span>{text}</h2>{b}</div>{l}'
def go(target, text, primary=False): return f'<button type="button" class="go-btn{" primary" if primary else ""}" data-goto="{target}">{text}</button>'
def tbl(head, rows, caption=None, cls="bk nt"):
    cap = f"<caption><b>Table {tabnum()}.</b> {caption}</caption>" if caption else ""
    return f'<div class="tbl"><table class="{cls}">{cap}<thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'

# 0 title
page("title", "Title", '''<div class="titlepage">
  <div class="tp-kicker">Project presentation</div>
  <h1>Keeping a table’s rules under RL fine-tuning</h1>
  <p class="tp-sub">An audit of what reinforcement learning does to the relationships inside a synthetic table, and a stage that repairs them</p>
  <div class="tp-rule"></div>
  <div class="tp-meta"><b>Atharva Lohare</b><span>November 2026</span></div>
</div>''', "titlep")

# 1 work done
page("work", "1 · Work done", title("1", "Work done", lead="We measured what RL fine-tuning does to the relationships inside a table, built a stage that repairs them, and tested both on six datasets.")
     + f'''<ol class="timeline">
  <li><div class="when">Oct 11–12</div><div class="what"><b>Rule mining in the pipeline</b><span>Rules and their targets come from each seed’s training rows; the test split stays sealed. <a href="#rules" data-goto="rules">Section 7.1</a></span></div></li>
  <li><div class="when">Oct 25–26</div><div class="what"><b>An audit of RL fine-tuning on Adult, three seeds</b><span>The DPO stage makes the rules several times less accurate. <a href="#dmg" data-goto="dmg">Section 5</a></span></div></li>
  <li><div class="when">Oct 26–28</div><div class="what"><b>Stage C, a second DPO stage that repairs them</b><span>The version that works uses pairs of whole rows; then Bank Marketing. <a href="#pipeline" data-goto="pipeline">Section 6</a></span></div></li>
  <li><div class="when">Oct 30 – Nov 5</div><div class="what"><b>Your suggestions</b><span>6,000 real rows instead of 1,000 + SMOTE, and fewer rules: “C, 20 rules”. <a href="#allset" data-goto="allset">Section 8.9</a></span></div></li>
  <li class="now"><div class="when">Nov 6–7</div><div class="what"><b>Four more datasets</b><span>Hotel, ACS Income, Census-KDD and Mushroom: six datasets and eight settings, three seeds each. <a href="#data" data-goto="data">Section 4.2</a></span></div></li>
</ol>''')

# 2 the setting
page("synth", "2 · The setting", title("2.1", "Fully synthetic tables", lead="A generator learns a table and writes a new one, row by row, that can be shared and used in place of the real one.")
     + '''<div class="numgrid2">
  <div class="npanel"><div class="nph">Why</div><ol class="abc">
    <li><span><b>Sharing.</b> Data about people can be released without releasing the people.</span></li>
    <li><span><b>Privacy.</b> No synthetic row is a real person’s record.</span></li>
    <li><span><b>More rows.</b> Small tables can be enlarged for training other models.</span></li></ol></div>
  <div class="npanel"><div class="nph">What a good synthetic table keeps</div><ol class="abc">
    <li><span><b>Each column on its own:</b> how often each value appears.</span></li>
    <li><span><b>The label:</b> how it depends on the other columns, which is what classifiers learn.</span></li>
    <li><span><b>The relationships between columns:</b> “married → male in 89% of rows”. This is our focus.</span></li></ol></div>
</div>
<div class="conclude"><div><b class="sans">Our scope.</b> “Relational” here means the relationships between the columns of one table, not links between tables.</div></div>''')

e0 = V3["examples_adult_s0"][0]
rt = e0["real_test"]
def rbar(lab, v, cls_m="m", note=None):
    return (f'<div class="rbar-lab">{lab}</div><div class="rbar"><span class="seg {cls_m}" style="width:{v * 100:.1f}%">male {round(v * 100)}%</span>'
            f'<span class="seg f" style="width:{(1 - v) * 100:.1f}%">{"" if v > 0.97 else (f"{round((1 - v) * 100)}%" if v > 0.8 else f"other {round((1 - v) * 100)}%")}</span></div>')
page("problem", "2 · The setting", title("2.2", "The problem: M rules a user cares about",
     lead="A real table carries regularities. A user names M of them, and a good synthetic table keeps each one as strong as it really is.")
     + f'''<div class="rake">
  <div class="rake-text">
    <div class="nph">One rule from Adult</div>
    <p><span class="rule-name">married → male</span> holds in {round(rt * 100)}% of real rows: most married people in the census are recorded as husbands, and {round((1 - rt) * 100)}% are not.</p>
    <p>A synthetic table can get this wrong in two ways:</p>
    <ol class="rk">
      <li><span><b>Too strong.</b> Every married person is male: the real exceptions are erased.</span></li>
      <li><span><b>Too weak.</b> Married people are male only as often as anyone is: the rule is erased.</span></li>
    </ol>
    <p class="nnote">The task: given a table and M such rules, generate a table that keeps every rule’s strength, not only one that predicts the label.</p>
  </div>
  <div class="rake-ex">
    <div class="nph">Share of married people who are male</div>
    {rbar("Real data (test split)", rt)}
    {rbar("Too strong (illustration)", 1.0)}
    {rbar("Too weak (illustration): the share of men overall", e0["base_test"])}
    <p class="nnote">Adult, seed 0. The share of men overall in the test split is {round(e0["base_test"] * 100)}%.</p>
  </div>
</div>''')

# 3 available work: the families, why RL, then RL fine-tuning in practice (ReTabSyn), which leads into the audit
page("avail", "3 · Available work", title("3.1", "From GANs to language models to RL fine-tuning",
     lead="Table generators have moved from GANs and diffusion models to language models, and the newest add a reinforcement-learning stage.")
     + '''<ol class="timeline">
  <li><div class="when">2019</div><div class="what"><b>GANs and VAEs</b><span>CTGAN and TVAE (Xu et al., NeurIPS 2019): a generator network learns the table, trained against a critic (GAN) or as an autoencoder (VAE).</span></div></li>
  <li><div class="when">2023</div><div class="what"><b>Diffusion models</b><span>TabDDPM (Kotelnikov et al., ICML 2023): rows are produced by gradually removing noise.</span></div></li>
  <li><div class="when">2023</div><div class="what"><b>Language models</b><span>GReaT (Borisov et al., ICLR 2023): each row is written as a sentence, “age is 39, sex is Male, …”, and a language model learns to write new ones.</span></div></li>
  <li class="now"><div class="when">2026</div><div class="what"><b>Reinforcement-learning fine-tuning</b><span>ReTabSyn (arXiv 2603.10823): GReaT, then fine-tuned with DPO so that classifiers trained on its tables do better.</span></div></li>
</ol>''')
page("whyrl", "3 · Available work", title("3.2", "Why reinforcement learning", lead="DPO is reinforcement learning without a separate reward model, and preferences are a natural way to state a property of a whole table.")
     + '''<div class="numgrid3">
  <div class="npanel"><div class="nph">1 · DPO is RL</div><p>It optimises the RL fine-tuning objective, “reward minus distance from the starting model” (Ouyang et al., NeurIPS 2022), solved directly from preference pairs (Rafailov et al., NeurIPS 2023).</p></div>
  <div class="npanel"><div class="nph">2 · Tables need preferences</div><p>“89% of married people are male” is true of a table, not of a row: no single row is right. But of two rows we can say which one moves the table toward 89%. That is a preference.</p></div>
  <div class="npanel"><div class="nph">3 · Same tool, new target</div><p>RL fine-tuning has so far been aimed at the label. The same tool can aim at the user’s M rules, and its optimum is then exactly the corrected table.</p></div>
</div>
<div class="conclude"><div><b class="sans">The maths</b> is in Section 7: the losses in 7.4, and where Stage C lands in 7.6.</div>''' + go("loss", "7.4 The losses ›") + "</div>")
page("retabsyn", "3 · Available work", title("3.3", "RL fine-tuning in practice: ReTabSyn",
     lead="ReTabSyn fine-tunes GReaT with DPO on pairs built around the class label, and judges the result by how well classifiers trained on its tables perform.")
     + fig(retabsyn_svg(), "ReTabSyn (arXiv 2603.10823). A is GReaT; B adds the DPO stage. Utility is the mean AUROC of six classifiers trained on the synthetic table and tested on the real test split.", "wide short")
     + '<div class="conclude"><div><b class="sans">The open question.</b> Classifier scores say how well a table predicts the label, not whether its other relationships keep their strength. A and B share one base model and the same training rows, so comparing them shows exactly what the RL stage does.</div>'
     + go("setup", "4. The audit ›", True) + "</div>")

# 4 the audit
page("setup", "4 · The audit", title("4.1", "How we audit the RL stage", lead="A against B, on the same rows and seeds, scored on a sealed test split, with the real training rows as the yardstick.")
     + fig(G["FIG"]["split"], "How one seed’s data is used: Adult with 1,000 training rows. The other datasets follow the same scheme; the 6,000-row settings draw 6,000 training rows. Only the training rows are used to find rules, set targets and train the models.", "wide short")
     + '''<div class="numgrid2">
  <div class="npanel"><div class="nph">The generator, as published</div><ol class="abc">
    <li><span>ReTabSyn’s own code (<code>main@59f4898</code>), with its known quirks kept.</span></li>
    <li><span>One added flag restores a missing separator. Without it, 80% of B’s rows on Adult seed 0 could not be read (0.80 → 0.07).</span></li></ol></div>
  <div class="npanel"><div class="nph">How every model is scored</div><ol class="abc">
    <li><span>10,000-row tables, three seeds; the test split is read only by the scorer.</span></li>
    <li><span><b>The floor:</b> the real training rows themselves, scored the same way. No table built from those rows should be expected to beat it.</span></li></ol></div>
</div>''')
drow = []
DOM = {"adult": "census income", "bank": "bank marketing calls", "hotel": "hotel bookings", "acs_income": "US census, 2018", "census_kdd": "US census", "mushroom": "biology"}
for d in IDS:
    f = FACT[d]
    drow.append(f"<tr><td class='l'><b>{NAME[d]}</b></td><td class='l'>{DOM.get(d, '')}</td><td class='l'>{TRAIN[d]}</td>"
                f"<td>{f['clean_rows']:,}</td><td>{f['columns']}</td><td>{f['test_rows']:,}</td><td>{' / '.join(str(x) for x in nt[d])}</td></tr>")
page("data", "4 · The audit", title("4.2", "The data: six datasets, eight settings",
     lead="Six public datasets from four domains, run in ReTabSyn’s setting, plus Adult and Bank with 6,000 real rows.")
     + tbl("<tr><th class='l'>Dataset</th><th class='l'>Domain</th><th class='l'>Training rows</th><th>Rows</th><th>Columns</th><th>Test rows</th><th>Target rules per seed</th></tr>", drow,
           "Rows and columns after cleaning, from the dataset cards; target rules from the scored runs. ReTabSyn’s setting is 1,000 real rows plus 5,000 SMOTE rows; the 6,000-real-row runs follow your suggestion of October 30.")
     + '<p class="nnote fn">Two other datasets (diabetes, BRFSS) had too few strong rules at 1,000 rows and were stopped before any model was trained.</p>')

# 5 shortcomings
SEL5 = [f'#dmg8[data-step="{st}"] .m{k}' for st in range(1, 5) for k in range(st, 5)]
CSS5 = (",".join(s + " .fade" for s in SEL5) + " { opacity: 0; transition-delay: 0s; }\n"
        + ",".join(s + " .slide" for s in SEL5) + " { opacity: 0; transform: translateX(var(--dx)); }\n")
DMG_NOTES = {"next": "Show next measure ›", "done": "All four shown", "notes": [
    "Grey is A, before DPO; the black tick is the real training rows. A sits close to them on every setting.",
    f"Utility: B beats A by more than 0.01 AUROC in only {len(gain3)} of 8 settings ({', '.join(NAME[d] for d in gain3)}).",
    f"Rule error: B is {rng([ratio[d] for d in IDS], lambda v: f'{v:.1f}')}× the floor on every setting; A stays close.",
    f"Hardening: B makes {rng([m(d, 'B', 'hardening') for d in IDS])} of soft rules near-certain; A makes {rng([m(d, 'A', 'hardening') for d in IDS], lambda v: f'{v * 100:.1f}%')}.",
    f"Exceptions kept: B keeps {rng([m(d, 'B', 'retention') for d in IDS], lambda v: f'{v:.2f}')} of the real exceptions; the real rows keep {rng([m(d, 'floor', 'retention') for d in IDS], lambda v: f'{v:.2f}')}."]}
page("dmg", "5 · What the audit found", title("5.1", "Four measures on all eight settings",
     lead=f"On every setting, B misses the rules by {rng([ratio[d] for d in IDS], lambda v: f'{v:.1f}')}× more than the real rows do; A, without RL, stays close.")
     + walkfig("dmg8", dmg8_svg("dmg8"), "A (before DPO) against B (ReTabSyn’s DPO), means of 3 seeds. Rule error: how far each rule’s strength is from the test split, on average. Hardening: rules that really hold in 70–97% of rows but are written in 99% or more. Exceptions kept: how many real exceptions survive (1.0 is right).",
               ["Start", "1. Utility", "2. Rule error", "3. Hardening", "4. Exceptions"], "short"))
page("rules3", "5 · What the audit found", title("5.2", "The damage, rule by rule", lead="Three rules from Adult: DPO weakens one and over-strengthens two.")
     + fig(rules_svg(["A", "B"]), "Three Adult rules, seed 0, as each table writes them. A stays close to real data; B pulls married → male down and pushes the other two far past their real values.", "wide short"))
FIG_RULES = FIGN[0]
page("buys", "5 · What the audit found", title("5.3", "What the damage buys", lead=f"The utility gain that would justify the damage appears in only {len(gain3)} of 8 settings.")
     + fig(util_svg(), "Mean AUROC of A and B, 3 seeds. Blue: B gains more than 0.01; orange: B loses more than 0.01.", "wide short")
     + '<div class="remark"><b>Our protocol.</b> 10,000-row tables and six classifiers on our datasets. ReTabSyn’s own datasets and settings differ, so this is not a re-test of its reported numbers.</div>')
r6 = [("adult", "adult_n6000"), ("bank", "bank_n6000")]
r6rows = [f"<tr><td class='l'><b>{NAME[a]}</b></td><td>{m(a, 'floor', 'target'):.3f} → {m(b, 'floor', 'target'):.3f}</td><td>{m(a, 'B', 'target'):.3f} → {m(b, 'B', 'target'):.3f}</td>"
          f"<td class='c'>{ratio[a]:.1f}× → {ratio[b]:.1f}×</td><td>{P(m(a, 'B', 'hardening'))} → {P(m(b, 'B', 'hardening'))}</td></tr>" for a, b in r6]
page("more", "5 · What the audit found", title("5.4", "More real data does not fix it",
     lead="With 6,000 real rows instead of 1,000 + SMOTE, the floor halves, but B does not follow it down.")
     + tbl("<tr><th class='l'>Dataset</th><th>Floor (rule error)</th><th>B (rule error)</th><th>B ÷ floor</th><th>B’s hardening</th></tr>", r6rows,
           "Each cell: 1,000 + SMOTE → 6,000 real rows, mean of 3 seeds.")
     + '<div class="conclude"><div><b class="sans">Reading.</b> The damage is not a SMOTE artefact: with more real rows the real data gets easier to match, and B moves further from it.</div></div>')
page("whyhap", "5 · What the audit found", title("5.5", "Why it happens", lead="The DPO pairs teach “right label over wrong label”. No pair asks the model to keep the 11% of rows that are exceptions.")
     + '''<ol class="next">
  <li><span><b>The pairs target the label.</b> Type I replaces the label; Type II changes one column of a correlated pair. Nothing else in the row is checked.</span></li>
  <li><span><b>DPO pushes probability toward the preferred rows.</b> The most common pattern in each context grows, and rare but real combinations shrink.</span></li>
  <li><span><b>AUROC only ranks.</b> A classifier trained on a table with exaggerated rules can still rank well, so the utility metric cannot see the damage.</span></li>
</ol>
<div class="conclude"><div><b class="sans">So:</b> the rules need their own training signal, built from the rules themselves.</div>''' + go("pipeline", "6. Our pipeline ›", True) + "</div>")

# 6 pipeline
page("pipeline", "6 · Our pipeline", title("6.1", "The pipeline and our additions", lead="A and B run unchanged. We add rule mining, Stage C after B, and the audit against the test split.")
     + fig(pipeline_svg(), "Blue boxes are added in this work; white boxes are ReTabSyn as published. Stage C reads only the training rows (through the rule targets) and B’s own samples; the test split is read only by the audit.", "wide tall"))
page("stagec", "6 · Our pipeline", title("6.2", "Stage C in four steps", lead="Stage C keeps training B with DPO, using only the training rows, the rule targets, and B’s own samples.")
     + fig(G["FIG"]["stagec"], "Stage C. Step 2 is raking (7.5); steps 3 and 4 are the pairs and the loss (7.6).", "wide short")
     + '<div class="jump"><span class="muted sans">The maths:</span>' + go("rake", "7.5 Raking ›") + go("pairs", "7.6 Pairs and loss ›") + "</div>")
c20rows = [f"<tr><td class='l'><b>{NAME[d]}</b></td><td class='l'>{TRAIN[d]}</td><td>{' / '.join(str(x) for x in nt[d])}</td><td class='c'>20</td></tr>" for d in IDS]
page("c20", "6 · Our pipeline", title("6.3", "“C, 20 rules”", lead="When a dataset has hundreds of rules, Stage C trains on 20 of them; every rule is still scored.")
     + '<div class="two-col">' + tbl("<tr><th class='l'>Setting</th><th class='l'>Training rows</th><th>Target rules (M), per seed</th><th class='c'>Stage C trains on</th></tr>", c20rows,
                                     "Plain C rakes B’s rows on all M target rules; “C, 20 rules” on 20 of them. Both are scored on every target and held-out rule.")
     + '''<div class="npanel"><div class="nph">Why fewer rules</div><p>Raking B’s rows to hundreds of rules at once puts almost all the weight on a few rows, so the pairs say little. Twenty rules keep the weights spread.</p>
<p class="nnote fn">Also tried: the 20 rules with the highest leverage. They did less well and were dropped.</p></div></div>''')

# 7 method
page("rules", "7 · Method", title("7.1", "Association rules", lead="Rules come from each seed’s training rows: found on one half, confirmed on the other. Support and confidence are defined here.")
     + '''<div class="defs">
  <div class="def"><div class="hd"><b>Support</b><span class="good">how common</span></div><div class="mathbox"><math display="block"><mrow><mtext>supp</mtext><mo stretchy="false">(</mo><mi>S</mi><mo stretchy="false">)</mo><mo>=</mo><mfrac><mrow><mo stretchy="false">|</mo><mtext>rows containing every item of </mtext><mi>S</mi><mo stretchy="false">|</mo></mrow><mrow><mo stretchy="false">|</mo><mtext>rows</mtext><mo stretchy="false">|</mo></mrow></mfrac></mrow></math></div><p>An item is “column = value”; numeric columns are binned.</p></div>
  <div class="def"><div class="hd"><b>Confidence of a rule A → b</b><span class="good">how strong</span></div><div class="mathbox"><math display="block"><mrow><mtext>conf</mtext><mo stretchy="false">(</mo><mi>A</mi><mo>→</mo><mi>b</mi><mo stretchy="false">)</mo><mo>=</mo><mfrac><mrow><mtext>supp</mtext><mo stretchy="false">(</mo><mi>A</mi><mo>∪</mo><mo stretchy="false">{</mo><mi>b</mi><mo stretchy="false">}</mo><mo stretchy="false">)</mo></mrow><mrow><mtext>supp</mtext><mo stretchy="false">(</mo><mi>A</mi><mo stretchy="false">)</mo></mrow></mfrac></mrow></math></div><p>Married → male has confidence CONF888 in Adult’s test split. A rule’s <b>target</b> <i>t</i> is its confidence on the training rows.</p></div>
</div>'''.replace("CONF888", f"{e0['real_test']:.3f}")
     + PARTS["proc"].replace('<div class="proc">', '<div class="proc two">').replace(
        "<b>De-duplicate</b> soft rules whose rows overlap more than 80% with a kept rule on the same right-hand side.",
        "<b>Remove near-duplicates:</b> when two soft rules predict the same value and cover mostly the same rows (over 80% overlap), keep only one.").replace(
        "60% of the columns give <i>target rules</i>, which Stage C calibrates; the rest give <i>held-out rules</i>, which it never sees.",
        "60% of the columns give <i>target rules</i>, which Stage C trains on; the rest give <i>held-out rules</i>, which it never sees."))
page("metrics", "7 · Method", title("7.2", "What we measure", lead="Each rule’s confidence in a synthetic table is compared with the real test split, and summarised four ways.")
     + PARTS["notation"] + PARTS["defs"]
     + '<div class="callout"><div><span>Headline: <b>share of B’s damage repaired</b> = (B − X) / (B − floor), on target-rule wMAE, per seed. 100% reaches the floor; 0% is no better than B.</span></div><div><span>Side effects: utility (mean AUROC), malformed rows (share of generated rows that cannot be read).</span></div></div>')
page("sources", "7 · Method", title("7.3", "Where the metrics come from") + '''<div class="numgrid2">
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
NOTATION = ('<div class="notation"><b class="sans">Notation.</b> A pair comes from one prompt: <i>y</i><sup>+</sup> is the chosen row, <i>y</i><sup>−</sup> the rejected one. '
            'π is the model being trained, π<sub>ref</sub> the frozen reference, σ the logistic function, β the DPO temperature. Rule <i>k</i> is <i>A<sub>k</sub></i> → <i>b<sub>k</sub></i> with target <i>t<sub>k</sub></i>; <i>w<sub>i</sub></i> is the weight of B’s row <i>i</i>.</div>')
page("loss", "7 · Method", title("7.4", "The losses: GReaT, DPO and ReTabSyn",
     lead="GReaT learns rows with the ordinary language-model log loss. DPO solves the RL fine-tuning objective from preference pairs, with no reward model, and ReTabSyn adds one penalty term.")
     + NOTATION + '<div class="defs">' + "".join(M74) + "</div>")
ex_b, ex_t = e0["B"], e0["t_train"]
page("rake", "7 · Method", title("7.5", "Calibration step 1: raking B’s rows to the M rules",
     lead="Each of B’s 30,000 rows gets a weight so that, counting weighted rows, every target rule holds exactly as often as in the training rows.")
     + '<div class="mathgrid"><div class="mcol">' + "".join(M75) + "</div>"
     + f'''<div class="rake-ex solo">
    <div class="nph">One rule, Adult seed 0: married → male</div>
    <div class="rbar-lab">B’s rows, before weighting</div>
    <div class="rbar"><span class="seg m" style="width:{ex_b * 100:.1f}%">male {round(ex_b * 100)}%</span><span class="seg f" style="width:{(1 - ex_b) * 100:.1f}%">female {round((1 - ex_b) * 100)}%</span></div>
    <div class="rbar-lab">After weighting: the training-row target</div>
    <div class="rbar"><span class="seg m" style="width:{ex_t * 100:.1f}%">male {round(ex_t * 100)}%</span><span class="seg f" style="width:{(1 - ex_t) * 100:.1f}%">{round((1 - ex_t) * 100)}%</span></div>
    <p class="nnote">Married men get weights above 1 and married women below 1. B over-produces married women, so their rows count less.</p>
  </div></div>''')
page("pairs", "7 · Method", title("7.6", "Calibration step 2: pairs, the loss, and where it lands",
     lead="Pairs of B’s own rows, preferring the heavier one by exactly its weight, make DPO’s best answer B re-weighted to the rules.")
     + '<div class="defs">' + "".join(M76) + "</div>"
     + '<div class="remark"><b>When this is exact.</b> For β = 1, for pairs below the cap of 3, and while the penalty term is inactive; C must also generalise from 12,000 pairs to every row. So far, in practice, C repairs part of the gap, not all of it (Section 8).</div>')
SETROWS = [("Pool", "30,000 rows from B, sampled at temperature 1.0"),
           ("Rules", "all target rules (C), or 20 of them (“C, 20 rules”); scoring always uses every rule"),
           ("Raking", "up to 200 sweeps, stop at 10<sup>−4</sup>; stuck rules skipped"),
           ("Pairs", "12,000 per seed; both rows share the first value; skip |log <i>w<sub>i</sub></i> − log <i>w<sub>j</sub></i>| &lt; 0.05; cap 3"),
           ("Loss", "soft-label DPO plus ReTabSyn’s penalty; β = 1, λ = 0.1; reference = frozen B"),
           ("Training", "learning rate 3 × 10<sup>−5</sup>, 1 epoch, batch 16"),
           ("How that was chosen", "a grid of learning rate {1, 3} × 10<sup>−5</sup> and epochs {1, 3} on Adult seed 0: the lowest rule error with utility within 0.01 of B. Bank’s own grid chose the same point; the other datasets reuse Adult’s"),
           ("Output", "a 10,000-row table from C, scored exactly like A and B")]
page("settings", "7 · Method", title("7.7", "Stage C, every setting on one page", lead="One set of Stage C settings for every dataset, chosen once on Adult.")
     + tbl("<tr><th class='l'>Step</th><th class='l'>Setting</th></tr>", [f"<tr><td class='l'><b>{a}</b></td><td class='l'>{b}</td></tr>" for a, b in SETROWS]))
TRIED = [("Pairs that change only the rule’s right-hand value (“given this row, prefer X over Y”)", "No repair on Adult: rule error 0.144–0.158 against B’s 0.146. Such pairs cannot change how many rows of each kind are written.", "ACTUAL"),
         ("Pairs of whole rows, weighted by raking (now Stage C)", "Works; became the method.", "ACTUAL"),
         ("Pairs at the rule’s own frequency (90/10)", "Overshoots to 0.95–1.00: DPO counts the reference’s knowledge twice.", "TOY simulation"),
         ("Hard filtering of rows", "No help on soft rules (0.079 → 0.081).", "STAND-IN generator")]
page("tried", "7 · Method", title("7.8", "What we tried before this design", lead="Three earlier designs failed and were dropped; the whole-row version is the one that works.")
     + tbl("<tr><th class='l'>Tried</th><th class='l'>What happened</th><th class='l'>Evidence</th></tr>",
           [f"<tr><td class='l'><b>{a}</b></td><td class='l'>{b}</td><td class='l muted'>{c}</td></tr>" for a, b, c in TRIED],
           "Only the first two are model results; the last two come from a toy simulation and a stand-in generator, used while designing the method."))

# 8 results
RES_NOTES = {"next": "Add next model ›", "done": "All four shown", "notes": [
    f"The black line is the floor, the real training rows: target-rule wMAE {m('adult', 'floor', 'target'):.3f}. A (grey), before DPO, is at {m('adult', 'A', 'target'):.3f}.",
    f"B (orange), after ReTabSyn’s DPO, rises to {m('adult', 'B', 'target'):.3f}, {ratio['adult']:.1f}× the floor.",
    f"C (light blue), on all target rules, comes down to {m('adult', 'C', 'target'):.3f}: {P(c0t['adult'])} of B’s damage repaired ({seeds(rep('adult', 'C', 'target'))}% by seed).",
    f"C with 20 rules (blue) comes to {m('adult', 'C20', 'target'):.3f}: {P(c20t['adult'])} repaired ({seeds(rep('adult', 'C20', 'target'))}% by seed). Held-out rules: {P(c20h['adult'])}."]}
for i, d in enumerate(IDS):
    n = f"8.{i + 1}"
    f = FACT[d]
    lead = (f"“C, 20 rules” repairs {P(c20t[d])} of B’s damage on target rules ({seeds(rep(d, 'C20', 'target'))}% by seed); plain C {P(c0t[d])}."
            if c20t[d] > 0 else f"Here Stage C does not repair: “C, 20 rules” {P(c20t[d])} ({seeds(rep(d, 'C20', 'target'))}% by seed), plain C {P(c0t[d])}.")
    cap = f"{NAME[d]}, {TRAIN[d]} rows, test split {f['test_rows']:,} rows: wMAE of target and held-out rules per seed and their mean. The black line is the floor."
    inner = results4(d, "r_" + d, walk=(d == "adult"))
    body = (walkfig("r_adult", inner, cap, ["Floor and A", "+ B", "+ C", "+ C, 20 rules"], "short") if d == "adult" else fig(inner, cap, "wide short"))
    if d == MUSH:
        ps, p20 = pstat[(d, "C")], pstat[(d, "C_greedy20")]
        body += (f'<div class="remark"><b>Why Mushroom is different.</b> Raking B’s 30,000 rows to its {rng(ps["raked"], str)} target rules leaves an effective '
                 f'{rng(ps["ess"], lambda v: f"{v * 100:.1f}%")} of the rows, and {rng(ps["capped"], lambda v: f"{v:,}")} of the 12,000 pairs hit the cap of 3 '
                 f'(20 rules: {rng(p20["capped"], lambda v: f"{v:,}")}; on every other setting at most {others_cap:,}). That is outside the range where 7.6 holds. '
                 f'Hardening still falls ({P(m(d, "B", "hardening"))} → {P(m(d, "C20", "hardening"))}), but exceptions overshoot ({m(d, "C20", "retention"):.2f} kept against the real {m(d, "floor", "retention"):.2f}).</div>')
    rname = NAME[d].replace(", 6k", ", 6,000 real rows") if d.endswith("n6000") else f"{NAME[d]}, 1,000 rows + SMOTE"
    page("res-" + d, "8 · Results", title(n, f"Results: {rname}", lead=lead) + body)

CSS8 = """
.walkfig .grow { transform-box: fill-box; transform-origin: 50% 100%; transition: transform 0.75s cubic-bezier(0.2, 0.7, 0.2, 1); }
.walkfig :is(.gB, .gC, .gC20) > .fade { transition: opacity 0.4s ease 0.5s; }
#r_adult[data-step="1"] :is(.gB, .gC, .gC20) .grow, #r_adult[data-step="2"] :is(.gC, .gC20) .grow, #r_adult[data-step="3"] .gC20 .grow { transform: scaleY(0); }
#r_adult[data-step="1"] :is(.gB, .gC, .gC20) > .fade, #r_adult[data-step="2"] :is(.gC, .gC20) > .fade, #r_adult[data-step="3"] .gC20 > .fade { opacity: 0; transition-delay: 0s; }
@media (prefers-reduced-motion: reduce) { .walkfig .grow, .walkfig :is(.gB, .gC, .gC20) > .fade { transition: none; } }
"""
allrows = [f"<tr><td class='l'><b>{NAME[d]}</b></td><td class='l'>{TRAIN[d]}</td><td>{P(c0t[d])}</td><td class='c'>{P(c20t[d])}</td><td>{P(c0h[d])}</td><td class='c'>{P(c20h[d])}</td></tr>" for d in WITH_C]
good20 = [c20t[d] for d in GOOD]
better = [d for d in WITH_C if c20t[d] > c0t[d]]
page("allset", "8 · Results", title("8.9", "All settings side by side",
     lead=f"“C, 20 rules” repairs {rng(good20)} of B’s damage on target rules in {len(GOOD)} of {len(WITH_C)} settings, and more than plain C in {len(better)}; on Mushroom it does not repair.")
     + fig(allset_svg(), "Share of B’s damage on target rules repaired, mean of 3 seeds; dots are single seeds. 100% would reach the floor.", "wide short")
     + tbl("<tr><th class='l'>Setting</th><th class='l'>Training rows</th><th>Target: C</th><th class='c'>Target: C, 20 rules</th><th>Held-out: C</th><th class='c'>Held-out: C, 20 rules</th></tr>", allrows, cls="bk nt compact"))
def cell2(d, key, f):
    return f"<td>{f(m(d, 'B', key))}</td><td class='c'>{f(m(d, 'C20', key))}</td>"
siderows = [f"<tr><td class='l'><b>{NAME[d]}</b></td>"
            f"<td class='muted'>{P(m(d, 'floor', 'hardening'))}</td>{cell2(d, 'hardening', P)}"
            f"<td class='muted'>{m(d, 'floor', 'retention'):.2f}</td>{cell2(d, 'retention', lambda v: f'{v:.2f}')}"
            f"<td class='muted'>{m(d, 'floor', 'utility'):.3f}</td>{cell2(d, 'utility', lambda v: f'{v:.3f}')}"
            f"{cell2(d, 'parse', lambda v: f'{v * 100:.1f}%')}</tr>" for d in WITH_C]
du = [m(d, "C20", "utility") - m(d, "B", "utility") for d in WITH_C]
pfall = [d for d in WITH_C if m(d, "C20", "parse") < m(d, "B", "parse")]
page("side", "8 · Results", title("8.10", "Side effects", lead=f"The repair keeps utility (within {S(min(du))} to {S(max(du))} AUROC of B) and reduces malformed rows in {len(pfall)} of {len(WITH_C)} settings.")
     + tbl("<tr class='grp'><th></th><th colspan='3'>Hardening (0% is right)</th><th colspan='3'>Exceptions kept (1.0 is right)</th><th colspan='3'>Utility (AUROC)</th><th colspan='2'>Malformed rows</th></tr>"
           "<tr><th class='l'>Setting</th><th>real</th><th>B</th><th class='c'>C, 20</th><th>real</th><th>B</th><th class='c'>C, 20</th><th>real</th><th>B</th><th class='c'>C, 20</th><th>B</th><th class='c'>C, 20</th></tr>",
           siderows, "Means of 3 seeds. “real” is the real training rows scored the same way; for utility, classifiers trained on them.", "bk nt side"))
page("rules3c", "8 · Results", title("8.11", "The same three rules after Stage C", lead="“C, 20 rules” moves each of the three Adult rules most of the way back toward real data.")
     + fig(rules_svg(["A", "B", "C"]), f"The rules of Figure {FIG_RULES}, now with “C, 20 rules” (blue). Adult, seed 0.", "wide short"))
d3rows = [f"<tr><td class='l'><b>{NAME[d]}</b></td><td>{P(mean(rep(d, 'D3', 'target')))}</td><td>{P(mean(rep(d, 'D3', 'heldout')))}</td>"
          f"<td>{rng(D3REP[d])}</td><td class='c'>{P(c20t[d])}</td><td class='c'>{P(c20h[d])}</td></tr>" for d in WITH_C]
page("d3", "8 · Results", title("8.12", "Fixing after sampling, or training it in",
     lead="Re-weighting and re-sampling B’s own rows (D3) matches the rules more closely, but it repeats rows and must be redone for every table; Stage C changes the model itself.")
     + tbl("<tr><th class='l'>Setting</th><th>D3: target</th><th>D3: held-out</th><th>D3: repeated draws</th><th class='c'>C, 20 rules: target</th><th class='c'>C, 20 rules: held-out</th></tr>", d3rows,
           "Share of B’s damage repaired, mean of 3 seeds. D3 draws 10,000 rows from B’s 30,000 with probability proportional to the raking weight; “repeated draws” is the share of its rows that are a second or later copy of the same row of B (range over seeds).")
     + '<div class="remark"><b>Reading.</b> D3 is the target Stage C trains toward (7.6), applied after sampling. It is better on the rules but copies rows (up to ' + P(max(max(v) for v in D3REP.values())) + ' of a table on Mushroom), cannot write rows B never wrote, and needs B’s pool and weights every time. Stage C is a model that writes fresh rows.</div>')

# 9 claims, 10 next
crow = "".join(f"<tr><td class='ds'>{NAME[d]}</td><td class='big{' low' if c20t[d] <= 0 else ''}'>{P(c20t[d])}</td><td class='big low'>{P(c0t[d])}</td></tr>" for d in WITH_C)
page("claims", "9 · What we can claim", title("9", "What we can claim") + f'''<div class="claims c8">
  <div class="nums"><table><thead><tr><th></th><th>C, 20 rules</th><th>C</th></tr></thead><tbody>{crow}</tbody></table>
    <p class="note">Share of B’s damage on target rules repaired, mean of 3 seeds.</p></div>
  <ul>
    <li><b>ReTabSyn’s RL stage damages the rules on all {len(IDS)} settings.</b>B is {rng([ratio[d] for d in IDS], lambda v: f"{v:.1f}")}× the floor and hardens {rng([m(d, "B", "hardening") for d in IDS])} of soft rules; its utility gain above 0.01 appears in {len(gain3)} of {len(IDS)}.</li>
    <li><b>“C, 20 rules” repairs about half of it in {len(GOOD)} of {len(WITH_C)} settings</b>({rng(good20)}, mean {P(mean(good20))}), keeps utility within {S(min(du))} to {S(max(du))} AUROC of B, and reduces malformed rows in {len(pfall)}.</li>
    <li><b>Mushroom is the exception.</b>With {rng(nt[MUSH], str)} target rules per seed the weights are extreme, nearly every pair is capped, and the repair is {P(c20t[MUSH])}.</li>
    <li><b>Limits.</b>A, with no RL, is still closer to the real rules than C on every setting; held-out rules are mixed ({rng([c20h[d] for d in WITH_C])}); re-weighting B’s output (D3) gets closer, at the cost of repeated rows.</li>
  </ul></div>''')
page("next", "10 · Next steps", title("10", "Next steps") + f'''<ol class="next">
  <li><span><b>Data size, as you suggested.</b> 3,000 / 6,000 / 9,000 / 12,000 training rows, and 6,000 against the full training pool ({FACT["adult"]["pool_rows"]:,} rows for Adult, {FACT["bank"]["pool_rows"]:,} for Bank; there is no 40,000 after the test split), with 1–2 seeds. Not run yet: it needs disk space first (16–17 GB per 6,000-row setting, measured on Adult and Bank).</span></li>
  <li><span><b>Datasets with many rules.</b> Why Stage C fails on Mushroom, and whether a smaller, spread-out rule set fixes it.</span></li>
  <li><span><b>A science-domain dataset,</b> if that is what was meant.</span></li>
  <li><span><b>Held-out rules.</b> Why the repair does not always carry over to rules Stage C never sees.</span></li>
  <li><span><b>Writing it up,</b> later.</span></li>
</ol>''')

# backup
page("qa", "Backup", title("B.1", "Questions we expect") + f'''<dl class="qa">
  <div><dt>Why not just use A?</dt><dd>A keeps the rules better. B is what people use for its classification gain; Stage C repairs B and keeps its utility, but in our runs that gain appears in only {len(gain3)} of {len(IDS)} settings.</dd></div>
  <div><dt>Is DPO really RL?</dt><dd>It optimises the same objective as RL fine-tuning, solved from preference pairs instead of a reward model (7.4). Its optimum is what makes Stage C work (7.6).</dd></div>
  <div><dt>Why 20 rules?</dt><dd>With hundreds of rules, raking puts nearly all the weight on a few rows. Twenty rules keep the weights spread and repair more in {len(better)} of {len(WITH_C)} settings (8.9).</dd></div>
  <div><dt>Are the datasets cherry-picked?</dt><dd>Every dataset we ran is shown, including Mushroom, where Stage C fails. Two more (diabetes, BRFSS) had too few strong rules and were stopped before any model ran.</dd></div>
  <div><dt>Does Stage C see the test split?</dt><dd>No. Mining, targets, pairs and tuning use the training rows only; the test split is read only by the scorer.</dd></div>
  <div><dt>Why not fix the rows after sampling?</dt><dd>That is D3 (8.12): closer on the rules, but it repeats B’s rows and must be redone for every table.</dd></div>
</dl>''')
seedrows = [f"<tr><td class='l'><b>{NAME[d]}</b></td><td>{seeds(rep(d, 'C', 'target'))}</td><td class='c'>{seeds(rep(d, 'C20', 'target'))}</td><td>{seeds(rep(d, 'C', 'heldout'))}</td><td class='c'>{seeds(rep(d, 'C20', 'heldout'))}</td><td>{seeds(rep(d, 'D3', 'target'))}</td></tr>" for d in WITH_C]
page("seeds", "Backup", title("B.2", "Every seed")
     + tbl("<tr><th class='l'>Setting</th><th>Target: C</th><th class='c'>Target: C, 20 rules</th><th>Held-out: C</th><th class='c'>Held-out: C, 20 rules</th><th>Target: D3</th></tr>", seedrows,
           "Share of B’s damage repaired (%), seeds 0 / 1 / 2. Source: runs/&lt;dataset&gt;/phase1/scores/*/summary.json."))

# ---------------------------------------------------------------- assemble
CSS = CSS5 + CSS8 + """
.numgrid2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; align-items: stretch; margin-bottom: 12px; }
.numgrid3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; align-items: stretch; margin-bottom: 12px; }
.numgrid2 .npanel, .numgrid3 .npanel { display: flex; flex-direction: column; }
.npanel { border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 14px 18px 16px; min-width: 0; background: #FFFFFF; }
.npanel p { font-size: 18px; }
.npanel ol.abc li { font-size: 17px; }
.nph { font-family: var(--sans); font-size: 13.5px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700; color: var(--navy); margin-bottom: 10px; }
table.bk.nt { font-size: 17px; }
table.bk.nt thead th { background: var(--panel); padding: 10px 12px; }
table.bk.nt td { padding: 9px 12px; }
table.bk.nt td.l { white-space: normal; line-height: 1.4; }
table.bk.src td { font-size: 15.5px; vertical-align: top; }
table.bk.src tbody tr:first-child td { border-top: 2px solid var(--ink); }
table.bk.src td:first-child { width: 38%; }
table.bk.side { font-size: 16px; }
table.bk.side td, table.bk.side thead th { padding: 7px 9px; }
table.bk thead tr.grp th { border-bottom: none; text-align: center; color: var(--navy); }
table.bk thead tr.grp + tr th { border-top: none; }
.nnote { font-family: var(--sans); font-size: 14px; color: var(--muted); margin: 10px 0 0; }
.nnote.fn { border-top: 1px solid var(--hair); padding-top: 8px; }
.tbtns { display: flex; flex-wrap: wrap; gap: 8px; }
.conclude { margin-top: 10px; }
.remark { margin-top: 10px; }
.rake { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 18px; border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 14px 18px 16px; background: #FFFFFF; }
.rake p { font-size: 17px; margin: 0 0 8px; }
ol.rk { margin: 0 0 6px; padding: 0; list-style: none; counter-reset: rk; display: grid; gap: 4px; }
ol.rk li { counter-increment: rk; display: grid; grid-template-columns: 26px minmax(0, 1fr); font-size: 16.5px; }
ol.rk li::before { content: counter(rk); font-family: var(--sans); font-weight: 700; color: var(--navy); }
.rake-ex { border-left: 1px solid var(--hair); padding-left: 18px; min-width: 0; }
.rake-ex.solo { border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 12px 18px 14px; background: #FFFFFF; }
.rbar-lab { font-family: var(--sans); font-size: 14.5px; color: var(--ink2); margin: 10px 0 4px; }
.rbar { display: flex; height: 34px; border: 1px solid var(--rule); border-radius: 4px; overflow: hidden; font-family: var(--sans); font-size: 14.5px; font-weight: 700; }
.rbar .seg { display: flex; align-items: center; padding: 0 10px; white-space: nowrap; overflow: hidden; }
.rbar .seg.m { background: var(--blue); color: #FFFFFF; }
.rbar .seg.f { background: var(--panel); color: var(--ink2); justify-content: flex-end; }
.mathgrid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 16px; align-items: start; }
.mcol { display: grid; gap: 12px; }
.def .mathbox math { font-size: 1.05em; }
.def .mathbox math + math { margin-top: 6px; }
.claims.c8 td.big { font-size: 34px; }
.claims.c8 td { padding: 4px 4px; }
.claims.c8 td.ds { font-size: 16px; }
.claims.c8 li { padding: 10px 0; font-size: 17px; }
table.bk.compact td { padding: 5px 12px; font-size: 17.5px; }
table.bk.compact thead th { padding: 7px 12px; font-size: 17px; }
@media (max-width: 860px) { .numgrid2, .numgrid3, .rake, .mathgrid { grid-template-columns: minmax(0, 1fr); } .rake-ex { border-left: none; padding-left: 0; } }
"""

OVERRIDES = """
/* deck 3: larger type throughout (the user, 2026-11-07); placed last so it wins */
body { font-size: 21px; }
.inner { max-width: 1440px; }
.run { font-size: 14px; }
.pfoot { font-size: 14.5px; }
.ptitle h2 { font-size: 40px; }
.lead { font-size: 22px; max-width: 1240px; line-height: 1.5; }
.titlepage h1 { font-size: 72px; max-width: 20ch; }
.tp-sub { font-size: 26px; color: var(--ink2); margin: 22px 0 0; max-width: 40ch; line-height: 1.4; }
.tp-meta { font-size: 23px; }
.timeline > li { grid-template-columns: 190px minmax(0, 1fr); padding: 17px 24px; }
.timeline .when { font-size: 17px; }
.timeline .what > b { font-size: 23px; }
.timeline .what > span { font-size: 20.5px; }
ol.abc li { font-size: 20px; }
.npanel ol.abc li { font-size: 19.5px; }
.npanel p { font-size: 21px; }
.nph { font-size: 15px; }
table.bk { font-size: 18px; }
table.bk caption { font-size: 16.5px; }
table.bk.nt { font-size: 19px; }
table.bk.src td { font-size: 17.5px; }
table.bk.side { font-size: 17.5px; }
.def p { font-size: 18px; }
.def .hd { font-size: 17.5px; }
.def .good, .mp .good { font-size: 14px; }
.notation { font-size: 18px; }
.proc li { font-size: 19px; }
.proc .box-label { font-size: 15px; }
.remark, .conclude { font-size: 19.5px; }
.callout { font-size: 18px; }
.fig figcaption { font-size: 17px; }
.stepnote { font-size: 19px; }
.steps button, .nav-btn { font-size: 16px; }
.go-btn, .pipe-btn { font-size: 16.5px; }
.claims li, .claims li b { font-size: 19px; }
.claims.c8 li { font-size: 18.5px; }
.claims .note { font-size: 15.5px; }
dl.qa dt { font-size: 19.5px; }
dl.qa dd { font-size: 19px; }
ol.next li { font-size: 22px; }
.nnote { font-size: 16px; }
.rake p { font-size: 20px; }
ol.rk li { font-size: 19.5px; }
.rbar-lab { font-size: 16.5px; }
.rbar { font-size: 16.5px; height: 40px; }
.legend { font-size: 17px; }
.mathbox math, .mathbox math * { font-family: "Source Serif 4", Georgia, "Times New Roman", serif; }
html.deck .fig svg { max-height: 470px; }
html.deck .fig.short svg { max-height: 420px; }
html.deck .fig.tall svg { max-height: 520px; }
"""
N = len(pages)
RUN = "Keeping a table’s rules under RL fine-tuning · Project presentation"
body = []
for i, (pid, label, b, cls) in enumerate(pages, 1):
    head = "" if pid == "title" else f'<div class="run"><span>{RUN}</span><span>{label}</span></div>'
    foot = "" if pid == "title" else f'<div class="pfoot">{i} / {N}</div>'
    body.append(f'<div class="frame"><article class="page {cls}" id="{pid}" data-label="{label}">{head}<div class="pcontent"><div class="inner">{b}</div></div>{foot}</article></div>')
NOTES = {"dmg8": DMG_NOTES, "r_adult": RES_NOTES}
tpl = open(SP + "/slides_gen/page2_template.html").read()
out = (tpl.replace("{{HEAD}}", PARTS["head"]).replace("{{PAGES}}", "\n".join(body))
          .replace("{{WALK_NOTES}}", json.dumps(NOTES, ensure_ascii=False)).replace("{{DMG_HIDE}}", CSS))
assert "{{" not in out
# "#static" (or "?static") shows every step-through in its final state, for converting the deck to slides
out = out.replace("  set(1);\n});", "  set(/[?#&]static/.test(location.href) ? last : 1);\n});", 1)
assert "static/.test" in out
out = out.replace("<title>ReTabSyn Rule Calibration</title>", "<title>ReTabSyn Project Presentation</title>")
out = out.replace("</style>", OVERRIDES + "</style>", 1)
open(SP + "/deck/retabsyn_project.html", "w").write(out)
print(N, "pages", len(out))
