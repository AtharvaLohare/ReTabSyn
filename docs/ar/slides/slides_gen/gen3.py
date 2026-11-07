import json, os, re, datetime
SP = "/u/student/2023/es23btech11010/ReTabSyn/docs/ar/slides"
ROOT = SP + "/deckroot"
D = json.load(open(SP + "/deck/data.json"))

# ---- design system: one face everywhere (Arial renders the same in slides, charts and PPTX); Georgia only for maths
BG, PANEL, HEADROW = "#FAFAF9", "#F1F3F5", "#EEF0F2"
INK, BODY, MUTED, RULE, GRID = "#1D2126", "#4D535B", "#8A9097", "#D8DBDF", "#ECEEF0"
BLUE, BLUE_T, ORANGE, AGREY = "#1F5BAA", "#E8EEF7", "#C4663A", "#B3B8BF"
FONT = "Arial, Helvetica, sans-serif"
MATH = "Georgia, 'Times New Roman', serif"
TOTAL = 19

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def mean(a): return sum(a) / len(a)
def T(x, y, s, size=22, fill=BODY, anchor="start", weight=400, family=FONT, italic=False):
    it = ' font-style="italic"' if italic else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{it}>{esc(s)}</text>'
def R(x, y, w, h, fill, stroke="none", sw=0, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def L(x1, y1, x2, y2, stroke, sw=1.5, marker=None, dash=None, cap="butt"):
    m = f' marker-end="url(#{marker})"' if marker else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}"{m}{d}/>'
def PL(points, stroke, sw=1.75, marker=None):
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{m}/>'
def C(cx, cy, r, fill, ring=None):
    rg = f' stroke="{ring}" stroke-width="3"' if ring else ""
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"{rg}/>'
def marker(mid, color):
    return f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>'
def svg(w, h, label, body, defs=""):
    return f'<svg aria-label="{esc(label)}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body}</svg>'
def bar(x, base, top, w, fill, r=4):
    return (f'<path d="M{x:.1f},{base:.1f} V{top+r:.1f} Q{x:.1f},{top:.1f} {x+r:.1f},{top:.1f} H{x+w-r:.1f} '
            f'Q{x+w:.1f},{top:.1f} {x+w:.1f},{top+r:.1f} V{base:.1f} Z" fill="{fill}"/>')
def legend(items, y=16, x=0, gap=44):
    out, lx = [], x
    for kind, color, label in items:
        if kind == "sq": out.append(R(lx, y - 9, 18, 18, color, rx=3))
        elif kind == "dot": out.append(C(lx + 9, y, 9, color))
        elif kind == "line": out.append(L(lx - 2, y, lx + 22, y, color, 3))
        elif kind == "tick": out.append(L(lx + 9, y - 13, lx + 9, y + 13, color, 4))
        out.append(T(lx + 30, y + 8, label, 22, BODY))
        lx += 30 + len(label) * 11.2 + gap
    return "".join(out)
STD = [("line", INK, "real training rows (floor)"), ("sq", AGREY, "A: before DPO"), ("sq", ORANGE, "B: ReTabSyn DPO"), ("sq", BLUE, "C: calibration DPO")]

# ---- pipeline diagram
def pipeline(ours):
    W = 1664
    X = lambda i: i * 236
    BW, BH = 206, 104
    R0, R1, R3 = 52, 252, 512
    out = []
    def box(i, y, name, l1, l2, kind, w=BW, pill=None, x=None):
        x = X(i) if x is None else x
        if kind == "orig": out.append(R(x, y, w, BH, "#FFFFFF", "#C3C8CF", 1.5, 10))
        elif kind == "hero": out.append(R(x, y, w, BH, BLUE, BLUE, 1.5, 10))
        else: out.append(R(x, y, w, BH, BLUE_T, BLUE, 1.5, 10))
        if pill: out.append(R(x + 14, y + 12, 26, 5, pill, rx=2.5))
        hero, cx = kind == "hero", x + w / 2
        out.append(T(cx, y + 42, name, 21, "#FFFFFF" if hero else INK, "middle", 700))
        out.append(T(cx, y + 70, l1, 19, "#D6E2F3" if hero else BODY, "middle"))
        out.append(T(cx, y + 93, l2, 19, "#D6E2F3" if hero else BODY, "middle"))
    OA = "#9AA0A8"
    cy1 = R1 + BH / 2
    out.append(R(1062, 4, 22, 18, "#FFFFFF", "#C3C8CF", 1.5, 4)); out.append(T(1094, 20, "ReTabSyn as published", 20, BODY))
    if ours: out.append(R(1356, 4, 22, 18, BLUE_T, BLUE, 1.5, 4)); out.append(T(1388, 20, "added in this work", 20, BODY))
    for i in range(4): out.append(L(X(i) + BW, cy1, X(i + 1) - 2, cy1, OA, 1.75, "ao"))
    out.append(L(X(4) + BW, cy1, X(6) - 2, cy1, OA, 1.75, "ao"))
    box(0, R1, "Full dataset", "Adult 45,222 rows", "Bank 45,211 rows", "orig")
    box(1, R1, "Training rows", "1,000 per seed", "seeds 0, 1 and 2", "orig")
    box(2, R1, "SMOTE", "+5,000 rows,", "interpolated", "orig")
    box(3, R1, "A · GReaT", "GPT-2 fine-tuned", "on rows as text", "orig", pill=AGREY)
    box(4, R1, "B · ReTabSyn DPO", "prefers real rows", "over perturbed ones", "orig", pill=ORANGE)
    box(6, R1, "Synthetic table", "10,000 rows", "per model and seed", "orig")
    if not ours: out.append(T(X(5) + BW / 2, cy1 - 12, "generates", 19, MUTED, "middle"))
    if ours:
        cy0 = R0 + BH / 2
        for i in (1, 2, 3): out.append(L(X(i) + BW, cy0, X(i + 1) - 2, cy0, BLUE, 1.75, "ab"))
        box(1, R0, "Mine", "FP-growth on", "500 training rows", "ours")
        box(2, R0, "Validate", "Fisher + Holm on", "the other 500 rows", "ours")
        box(3, R0, "Set targets", "confidence of each", "rule on 1,000 rows", "ours")
        box(4, R0, "Rule sets", "target, held-out", "and hard rules", "ours")
        xm1 = X(1) + BW / 2
        out.append(L(xm1, R1, xm1, R0 + BH + 2, BLUE, 1.75, "ab")); out.append(T(xm1 + 12, (R0 + BH + R1) / 2 + 7, "split 500 / 500", 19, BLUE))
        xc = X(5) + BW / 2
        out.append(PL(f"{X(4) + BW},{R0 + 78} {xc},{R0 + 78} {xc},{R1 - 2}", BLUE, 1.75, "ab"))
        out.append(T(xc + 12, (R0 + BH + R1) / 2 + 7, "targets", 19, BLUE))
        out.append(L(X(4) + BW, cy1, X(5) - 2, cy1, BLUE, 1.75, "ab"))
        box(5, R1, "C · Calibration", "DPO, starts from B;", "pairs of B’s rows", "hero", pill="#FFFFFF")
        box(0, R3, "Test split", "20% of the data,", "used only to score", "ours")
        ax, aw = X(1), X(6) + BW - X(1)
        out.append(R(ax, R3, aw, BH, BLUE_T, BLUE, 1.5, 10))
        out.append(T(ax + aw / 2, R3 + 42, "Audit: score every table against the test split", 22, INK, "middle", 700))
        out.append(T(ax + aw / 2, R3 + 70, "rule metrics: wMAE, exaggeration, hardening rate, exception retention", 19, BODY, "middle"))
        out.append(T(ax + aw / 2, R3 + 93, "utility: mean AUROC of six classifiers trained on the table, as in ReTabSyn", 19, BODY, "middle"))
        x0c = X(0) + BW / 2
        mid = (R1 + BH + R3) / 2 + 7
        out.append(L(x0c, R1 + BH, x0c, R3 - 2, BLUE, 1.75, "ab")); out.append(T(x0c + 12, mid, "20% held out", 19, BLUE))
        out.append(L(X(0) + BW, R3 + BH / 2, X(1) - 2, R3 + BH / 2, BLUE, 1.75, "ab"))
        out.append(L(xm1, R1 + BH, xm1, R3 - 2, BLUE, 1.75, "ab")); out.append(T(xm1 + 12, mid, "real rows = floor", 19, BLUE))
        for i in (3, 4, 5): out.append(L(X(i) + BW / 2, R1 + BH, X(i) + BW / 2, R3 - 2, BLUE, 1.75, "ab"))
        out.append(T(X(3) + BW / 2 + 12, mid, "10,000 rows each", 19, BLUE))
        out.append(PL(f"{X(4) + BW},{R0 + 26} 1650,{R0 + 26} 1650,{R3 + BH / 2} {X(6) + BW + 2},{R3 + BH / 2}", BLUE, 1.75, "ab"))
        out.append(T(1638, mid, "mined rules", 19, BLUE, "end"))
    H = R3 + BH + 4 if ours else R1 + BH + 4
    return svg(W, H, "ReTabSyn pipeline" + (" with our additions" if ours else " as published"), "".join(out), marker("ao", OA) + marker("ab", BLUE))

# ---- before/after DPO dumbbells
def dumbbells():
    W, H = 1664, 600
    specs = [("utility", "Utility (mean AUROC)", "higher is better", (0.6, 0.85), [0.6, 0.7, 0.8], lambda v: f"{v:.3f}"),
             ("target", "Rule error (target-rule wMAE)", "lower is better", (0, 0.16), [0, 0.05, 0.1, 0.15], lambda v: f"{v:.3f}"),
             ("hardening", "Hardening rate", "lower is better", (0, 0.3), [0, 0.1, 0.2, 0.3], lambda v: f"{round(v*100)}%"),
             ("retention", "Exception retention", "1.0 is right", (0, 1.05), [0, 0.5, 1.0], lambda v: f"{v:.2f}")]
    out = [legend([("dot", AGREY, "A: before DPO"), ("dot", ORANGE, "B: ReTabSyn DPO"), ("tick", INK, "real data")]),
           T(1664, 24, "means of 3 seeds", 22, MUTED, "end")]
    for k, (key, title, sub, dom, ticks, fmt) in enumerate(specs):
        ox, oy = (k % 2) * 864, 64 + (k // 2) * 272
        out.append(T(ox, oy + 26, title, 26, INK, weight=700)); out.append(T(ox + len(title) * 14.5 + 14, oy + 26, sub, 22, MUTED))
        x0, x1 = ox + 100, ox + 580
        X = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
        for t in ticks:
            out.append(L(X(t), oy + 56, X(t), oy + 210, GRID, 1.5))
            out.append(T(X(t), oy + 240, fmt(t), 20, MUTED, "middle"))
        for j, (d, name) in enumerate((("adult", "Adult"), ("bank", "Bank"))):
            y = oy + 96 + j * 74
            m = D[d]["metrics"]; a, b, r = mean(m["A"][key]), mean(m["B"][key]), mean(m["floor"][key])
            out.append(T(ox, y + 8, name, 22, INK))
            out.append(L(X(a), y, X(b), y, "#D3D7DC", 4, cap="round"))
            out.append(L(X(r), y - 18, X(r), y + 18, INK, 4))
            out.append(C(X(a), y, 11, AGREY, BG)); out.append(C(X(b), y, 11, ORANGE, BG))
            out.append(T(x1 + 30, y + 8, f"{fmt(a)}  →  {fmt(b)}", 22, INK))
    return svg(W, H, "Before and after ReTabSyn's DPO", "".join(out))

# ---- rule confidences
def rule_text(r):
    lhs, rhs = r[1:-1].split("} -> {")
    return " and ".join(x.replace("=", " = ") for x in lhs.split(", ")) + "  →  " + rhs.replace("=", " = ")
def rule_dots(items, keys):
    W, rowH, top = 1664, 160, 60
    H = top + len(items) * rowH + 30
    x0, x1 = 0, 1060
    X = lambda v: x0 + v * (x1 - x0)
    col = {"A": AGREY, "B": ORANGE, "C": BLUE}
    names = {"A": "A: before DPO", "B": "B: ReTabSyn DPO", "C": "C: calibration DPO"}
    out = [legend([("tick", INK, "real data (test split)")] + [("dot", col[k], names[k]) for k in keys]), T(1664, 24, "seed 0", 22, MUTED, "end")]
    for i, (ds, e) in enumerate(items):
        y = top + i * rowH
        rt = rule_text(e["rule"])
        out.append(T(0, y + 34, rt, 26, INK, weight=700)); out.append(T(len(rt) * 14.2 + 20, y + 34, ds, 22, MUTED))
        ay = y + 92
        for t in (0, .25, .5, .75, 1): out.append(L(X(t), ay - 22, X(t), ay + 22, GRID, 1.5))
        out.append(L(x0, ay, x1, ay, RULE, 2))
        out.append(L(X(e["real_test"]), ay - 24, X(e["real_test"]), ay + 24, INK, 4))
        for k in keys: out.append(C(X(e[k]), ay, 13, col[k], BG))
        tx = x1 + 70
        out.append(T(tx, ay + 9, "real", 22, MUTED)); out.append(T(tx + 50, ay + 9, f"{round(e['real_test']*100)}%", 26, INK, weight=700))
        tx += 140
        for k in keys:
            out.append(C(tx + 9, ay, 9, col[k])); out.append(T(tx + 26, ay + 9, f"{round(e[k]*100)}%", 26, INK, weight=700)); tx += 116
    ly = top + len(items) * rowH + 10
    for t in (0, .25, .5, .75, 1): out.append(T(X(t), ly, f"{int(t*100)}%", 20, MUTED, "middle"))
    return svg(W, H, "Rule confidences in real data and in each model's table", "".join(out))

# ---- Stage C in four steps
def stagec():
    W, H = 1664, 290
    bw, gap = 380, 48
    steps = [("1", "B writes 30,000 rows", ["its own samples, with", "B’s distorted mix of rows"], False),
             ("2", "Weight every row", ["over-produced rows get", "weight below 1; the weighted", "rows match the targets"], True),
             ("3", "Build 12,000 pairs", ["two whole rows that start", "the same way; the heavier", "row is preferred"], True),
             ("4", "Train C with DPO", ["starts at B, with frozen B", "as reference; C then writes", "the corrected mix itself"], True)]
    out = []
    for i, (n, name, lines, ours) in enumerate(steps):
        x = i * (bw + gap)
        out.append(R(x, 10, bw, 270, BLUE_T if ours else "#FFFFFF", BLUE if ours else "#C3C8CF", 1.5, 12))
        out.append(C(x + 44, 62, 20, BLUE if ours else AGREY)); out.append(T(x + 44, 70, n, 22, "#FFFFFF", "middle", 700))
        out.append(T(x + 80, 70, name, 25, INK, weight=700))
        for j, l in enumerate(lines): out.append(T(x + 28, 132 + j * 36, l, 23, BODY))
        if i < 3: out.append(L(x + bw + 6, 145, x + bw + gap - 6, 145, BLUE, 2, "ab"))
    return svg(W, H, "Stage C in four steps", "".join(out), marker("ab", BLUE))

# ---- data split
def split_fig():
    W, H = 1664, 236
    out = [T(0, 22, "Adult, one seed", 22, MUTED)]
    pw = 1664 * 0.8 - 8
    out.append(R(0, 36, pw, 62, "#FFFFFF", "#C3C8CF", 1.5, 8)); out.append(R(0, 36, 30, 62, BLUE, rx=6))
    out.append(T(pw / 2 + 15, 75, "pool: 36,177 rows (80%)", 24, INK, "middle", 700))
    out.append(R(pw + 8, 36, 1664 - pw - 8, 62, "#F6EBE4", ORANGE, 1.5, 8))
    out.append(T(pw + 8 + (1664 - pw - 8) / 2, 75, "test split: 9,045 rows", 22, INK, "middle", 700))
    out.append(f'<path d="M0,98 L0,160 M30,98 L1664,160" stroke="{BLUE}" stroke-width="1.75" stroke-dasharray="6 6" fill="none"/>')
    out.append(T(56, 136, "1,000 training rows drawn from the pool", 21, BLUE))
    for j, (x, a, b) in enumerate(((0, "mining half: 500 rows", "FP-growth finds candidate rules"), (836, "validation half: 500 rows", "a Fisher test confirms each rule"))):
        out.append(R(x, 164, 828, 70, BLUE_T, BLUE, 1.5, 8))
        out.append(T(x + 414, 194, a, 24, INK, "middle", 700)); out.append(T(x + 414, 222, b, 20, BODY, "middle"))
    return svg(W, H, "Data split", "".join(out))

# ---- formulas (Georgia, subscripts as tspans)
def mtext(x, y, s, size=34, anchor="middle"):
    parts = re.split(r"(_\w)", s)
    body = ""
    for p_ in parts:
        if p_.startswith("_"): body += f'<tspan dy="9" font-size="{int(size*0.62)}">{esc(p_[1:])}</tspan><tspan dy="-9"></tspan>'
        else: body += esc(p_)
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MATH}" font-size="{size}" fill="{INK}" text-anchor="{anchor}" font-style="italic">{body}</text>'
def frac(x, y, num, den, w):
    return mtext(x + w / 2, y - 14, num) + L(x, y, x + w, y, INK, 1.5) + mtext(x + w / 2, y + 42, den)
def formula(kind):
    W, H = 700, 140
    o = []
    if kind == "wmae": o += [mtext(0, 82, "wMAE  =", anchor="start"), frac(150, 70, "Σ w_k · |ĉ_k − c_k|", "Σ w_k", 300)]
    if kind == "exag": o += [mtext(0, 82, "Exag  =", anchor="start"), frac(140, 70, "Σ w_k · (ĉ_k − c_k) · sign(c_k − r_k)", "Σ w_k", 540)]
    if kind == "hard": o += [mtext(0, 82, "H  =", anchor="start"), frac(84, 70, "soft rules with ĉ ≥ 0.99", "all soft rules", 420)]
    if kind == "er": o += [mtext(0, 82, "ER  =  median over soft rules of", anchor="start", size=30), frac(470, 70, "1 − ĉ", "1 − c", 140)]
    return svg(W, H, {"wmae": "wMAE", "exag": "Exaggeration", "hard": "Hardening rate", "er": "Exception retention"}[kind], "".join(o))

# ---- results chart
def results_chart(d):
    W, H = 1664, 540
    M = D[d]["metrics"]
    allv = [v for k in ("floor", "A", "B", "C") for g in ("target", "heldout") for v in M[k][g]]
    ymax = -(-max(allv) * 1.12 // 0.05) * 0.05
    y0, ph = 150, 316; base = y0 + ph
    Y = lambda v: base - v / ymax * ph
    pw, bw, gap = 760, 34, 5
    gw = pw / 4
    fill = {"A": AGREY, "B": ORANGE, "C": BLUE}
    out = [legend(STD)]
    t = 0.0
    while t <= ymax + 1e-9:
        out.append(L(64, Y(t), W, Y(t), GRID, 1.5)); out.append(T(50, Y(t) + 7, f"{t:.2f}", 20, MUTED, "end")); t += 0.05
    for pi, (g, head) in enumerate((("target", "Target rules"), ("heldout", "Held-out rules"))):
        x0 = 80 + pi * (pw + 64)
        rep = [(M["B"][g][s] - M["C"][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]
        out.append(T(x0, 84, f"{head}: {round(mean(rep)*100)}% of B’s damage repaired", 26, INK, weight=700))
        out.append(T(x0, 116, "per seed: " + ", ".join(f"{round(r*100)}%" for r in rep), 22, MUTED))
        out.append(L(x0 + gw * 3, y0 - 10, x0 + gw * 3, base, RULE, 1.5))
        for gi in range(4):
            cx = x0 + gw * (gi + 0.5); bx0 = cx - (3 * bw + 2 * gap) / 2
            v = {k: (mean(M[k][g]) if gi == 3 else M[k][g][gi]) for k in ("floor", "A", "B", "C")}
            for j, k in enumerate(("A", "B", "C")):
                x = bx0 + j * (bw + gap)
                out.append(bar(x, base, Y(v[k]), bw, fill[k]))
                if gi == 3 and k != "A":
                    dy = 18 if (k == "B" and abs(v["B"] - v["C"]) < 0.012) else 0
                    out.append(T(x + bw / 2, Y(v[k]) - 10 - dy, f"{v[k]:.3f}", 20, INK, "middle", 700))
            out.append(L(bx0 - 9, Y(v["floor"]), bx0 + 3 * bw + 2 * gap + 9, Y(v["floor"]), INK, 3))
            out.append(T(cx, base + 34, "Mean" if gi == 3 else f"Seed {gi}", 22, INK if gi == 3 else BODY, "middle", 700 if gi == 3 else 400))
        out.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    return svg(W, H, f"{d}: target and held-out rule wMAE", "".join(out))

# ---- confidence bands chart
def bands_chart():
    W, H = 1664, 520
    fill = {"A": AGREY, "B": ORANGE, "C": BLUE}
    vals = {d: {b: {k: mean(D[d]["bands"][b][k]) for k in ("floor", "A", "B", "C")} for b in ("< 0.8", ">= 0.8")} for d in ("adult", "bank")}
    top = max(v for d in vals for b in vals[d] for v in vals[d][b].values())
    ymax = -(-top * 1.15 // 0.05) * 0.05
    y0, ph = 110, 300; base = y0 + ph
    Y = lambda v: base - v / ymax * ph
    out = [legend(STD)]
    t = 0.0
    while t <= ymax + 1e-9:
        out.append(L(64, Y(t), W, Y(t), GRID, 1.5)); out.append(T(50, Y(t) + 7, f"{t:.2f}", 20, MUTED, "end")); t += 0.05
    bw, gap = 54, 6
    for pi, (d, name) in enumerate((("adult", "Adult"), ("bank", "Bank"))):
        x0, pw = 80 + pi * 824, 760
        out.append(T(x0, 84, name, 26, INK, weight=700))
        for gi, (b, lab) in enumerate((("< 0.8", "confidence below 0.8"), (">= 0.8", "confidence 0.8 and above"))):
            cx = x0 + pw / 4 * (2 * gi + 1); bx0 = cx - (3 * bw + 2 * gap) / 2
            v = vals[d][b]
            for j, k in enumerate(("A", "B", "C")):
                x = bx0 + j * (bw + gap)
                out.append(bar(x, base, Y(v[k]), bw, fill[k]))
                if k != "A": out.append(T(x + bw / 2, Y(v[k]) - 10, f"{v[k]:.3f}", 20, INK, "middle", 700))
            out.append(L(bx0 - 10, Y(v["floor"]), bx0 + 3 * bw + 2 * gap + 10, Y(v["floor"]), INK, 3))
            out.append(T(cx, base + 36, lab, 22, INK, "middle", 700))
            out.append(T(cx, base + 66, "rules per seed: " + ", ".join(str(x) for x in D[d]["bands"][b]["n"]), 20, MUTED, "middle"))
        out.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    return svg(W, H, "Target-rule wMAE by confidence band", "".join(out))

# ---- slide frame
def section(sid, n, body, notes, extra="", footer=True):
    f = (f'<p style="position:absolute;left:128px;bottom:56px;width:1200px;font-size:24px;color:{MUTED}">Calibrating ReTabSyn’s association rules</p>'
         f'<p style="position:absolute;right:128px;bottom:56px;width:200px;font-size:24px;color:{MUTED};text-align:right">{n}</p>') if footer else ""
    return (f'<section id="{sid}" data-transition="fade" style="background:{BG};color:{INK};font-family:{FONT};'
            f'padding:120px 128px 160px;display:flex;flex-direction:column;gap:40px{extra}">\n{body}\n{f}<aside>{esc(notes)}</aside>\n</section>\n')
def title(s, lead=None):
    h = f'<h2 style="font-family:{FONT};font-size:60px;font-weight:700;line-height:1.15;letter-spacing:-1px;color:{INK}">{s}</h2>'
    if lead: h += f'<p style="font-size:30px;line-height:1.4;color:{BODY}">{lead}</p>'
    return f'<div style="display:flex;flex-direction:column;gap:14px">{h}</div>'
def p(s, size=28, color=BODY, extra=""): return f'<p style="font-size:{size}px;line-height:1.45;color:{color}{extra}">{s}</p>'
def h3(s, color=INK, size=34): return f'<h3 style="font-family:{FONT};font-size:{size}px;font-weight:700;line-height:1.2;color:{color}">{s}</h3>'
def col(inner, top=RULE, w=2): return f'<div style="flex:1;display:flex;flex-direction:column;gap:14px;border-top:{w}px solid {top};padding:26px 0 0 0">{inner}</div>'
def table(rows, widths, size=26, aligns=None, bold_col=None):
    out = [f'<table style="font-family:{FONT};font-size:{size}px;color:{INK}">']
    for ri, r in enumerate(rows):
        bg = f' style="background:{HEADROW}"' if ri == 0 else ""
        cells = []
        for ci, c in enumerate(r):
            st = [f"width:{widths[ci]}%"] if ri == 0 else []
            st.append(f"text-align:{(aligns or ['left'] + ['right'] * (len(r) - 1))[ci]}")
            if ri == 0: st.append(f"color:{BODY}")
            if ri > 0 and ci == bold_col: st.append(f"color:{BLUE}")
            tag = "th" if ri == 0 else "td"
            cells.append(f'<{tag} style="{";".join(st)}">{c}</{tag}>')
        out.append(f"<tr{bg}>" + "".join(cells) + "</tr>")
    return "".join(out) + "</table>"

order = ["cover", "update", "pipe-orig", "pipe-ours", "mining", "metrics1", "metrics2", "audit", "examples", "stagec",
         "adult-chart", "adult-tables", "bank-chart", "bank-tables", "examples-c", "bands", "summary", "faq", "next"]
num = {sid: i + 1 for i, sid in enumerate(order)}
S = {}
NOTES = {
 "cover": "Two datasets, three seeds each. ReTabSyn's DPO makes rule strengths about three times less accurate than the model before DPO. Our Stage C repairs about half of that and keeps the utility gain.",
 "update": "FDs stopped because an FD is a table-wide property and DPO edits one row at a time. Rule confidence is a number per rule that we can measure and target. Srijith shared how he approaches FD preservation.",
 "pipe-orig": "ReTabSyn as published. GReaT, our A, is fine-tuned on 1,000 rows plus 5,000 SMOTE rows. DPO, our B, prefers each real row over a copy with its label or one column perturbed. We run A and B exactly as published.",
 "pipe-ours": "Our three additions in blue: rule mining on the same 1,000 training rows; Stage C after B, using the rule targets; and an audit that scores every table, including the real rows as a floor, against the 20% test split.",
 "mining": "Rules are mined on one half of the training rows and confirmed on the other, so chance patterns drop out. Targets use all 1,000 rows. 60% of right-hand columns give target rules; the rest are held out to test carry-over. Bank uses the same split: pool 36,168, test 9,043.",
 "metrics1": "wMAE is the headline: the average error in rule confidence, weighted by how common each rule's situation is. Exaggeration gives the direction: positive means associations come out too strong.",
 "metrics2": "Hardening counts soft rules that become absolute. Exception retention measures how many real exceptions survive: 0.19 means four out of five are gone.",
 "audit": "Means of 3 seeds. Utility rises slightly, as the paper reports. Target-rule wMAE goes from 0.043 to 0.127 on Adult and 0.046 to 0.144 on Bank. 16% and 27% of soft rules become near-certain; exception retention falls to 0.51 and 0.24. AUROC is rank-based, so it cannot see this.",
 "examples": "Three rules from seed 0. A matches real data each time. B pushes the first two from about 60% to over 90%, and pulls married to male down from 89% to 70%. The damage goes both ways.",
 "stagec": "Stage C uses only the training rows, through the targets, and B's own samples. Weighting rows makes the weighted table match the targets; DPO then teaches the model to write that mix itself. Whole rows are needed because part of the error is the mix of row types; our first version used one-value pairs and repaired nothing.",
 "adult-chart": "Black line: the real 1,000 rows, the best we can expect. B sits far above it. C closes about half the gap on target rules and 39% on held-out rules, on every seed.",
 "adult-tables": "Mined are the candidates on 500 rows; validated on the other 500. C halves hardening, keeps more exceptions and has the fewest broken rows. Utility stays close to B.",
 "bank-chart": "Same picture on target rules: 55% repaired. Held-out rules barely move on Bank. The duration column is dropped because it is only known after the call.",
 "bank-tables": "On Bank, even reweighting B's rows so every target rule matches exactly leaves the held-out error where B put it, so the held-out gap is a property of Bank, not of C.",
 "examples-c": "The same three rules after Stage C. Bank primary to blue-collar: real 57%, B 94%, C 62%. Divorced to female: real 60%, B 91%, C 73%. Married to male: real 89%, B 70%, C 87%.",
 "bands": "The confidence-0.8 question. B's error is largest below 0.8 on both datasets, and C lowers both bands.",
 "summary": "About half the damage repaired, on every seed, at almost no utility cost. Carry-over to unseen rules works on Adult but not on Bank. Controls and the C story are for next meeting.",
 "faq": "Backup slide for questions.",
 "next": "Keep the debugging story of Stage C for next time.",
}

S["cover"] = (f'<section id="cover" data-transition="fade" style="background:{BG};color:{INK};font-family:{FONT};padding:128px;display:flex;flex-direction:column;justify-content:space-between">\n'
    f'<p style="font-size:26px;color:{MUTED}">Progress update · 29 October 2026</p>'
    f'<div style="display:flex;flex-direction:column;gap:28px"><h1 style="font-family:{FONT};font-size:92px;font-weight:700;line-height:1.05;letter-spacing:-2px;color:{INK}">Calibrating ReTabSyn’s<br>association rules</h1>'
    f'<p style="font-size:34px;line-height:1.4;color:{BODY}">How ReTabSyn’s DPO distorts rule confidence,<br>and a calibration stage that repairs about half of it</p></div>'
    f'<div style="display:flex;gap:40px;border-top:2px solid {RULE};padding:28px 0 0 0"><p style="font-size:28px;font-weight:700;color:{INK}">Atharva Lohare</p>'
    f'<p style="font-size:28px;color:{MUTED}">Adult and Bank · three seeds each</p></div>\n<aside>{esc(NOTES["cover"])}</aside>\n</section>\n')
S["update"] = section("update", num["update"], "\n".join([title("Work update"),
    '<div style="display:flex;gap:64px">'
    + col(h3("Functional dependencies: stopped") + p("An FD has to hold across pairs of rows. DPO edits one row at a time, so it cannot enforce one."))
    + col(h3("Now: association-rule confidence", BLUE) + p("“education = primary → job = blue-collar” holds 57% of the time in Bank. Does ReTabSyn keep that 57%, and can DPO repair it if not?"), BLUE, 4)
    + col(h3("Sync-up with Srijith") + p("Went through his approach to preserving FDs."))
    + "</div>"]), NOTES["update"])
S["pipe-orig"] = section("pipe-orig", num["pipe-orig"], "\n".join([title("ReTabSyn as published"), pipeline(False),
    p("A is GReaT, fine-tuned on the training rows plus SMOTE rows. B is ReTabSyn’s DPO stage: each real row is preferred over a copy with its label or one column perturbed.")]), NOTES["pipe-orig"])
S["pipe-ours"] = section("pipe-ours", num["pipe-ours"], "\n".join([title("What we added"), pipeline(True)]), NOTES["pipe-ours"])
steps = [("Bin", "numeric columns into 5 bins fitted on the training rows"),
         ("Mine", "500 rows with FP-growth: support ≥ 2%, confidence ≥ 0.5, lift ≥ 1.2"),
         ("Validate", "on the other 500 rows: one-sided Fisher test, Holm-corrected"),
         ("Set targets", "each rule’s confidence on all 1,000 rows; ≥ 0.98 is a hard rule"),
         ("De-duplicate", "drop rules that overlap more than 80% with a kept rule"),
         ("Split", "by right-hand column: 60% give target rules, the rest held-out rules")]
stp = lambda i, a, b: (f'<div style="display:flex;gap:20px;align-items:baseline"><p style="font-size:28px;font-weight:700;color:{BLUE}">{i}</p>'
                       f'<p style="font-size:28px;line-height:1.4;color:{BODY}"><b><span style="color:{INK}">{a}</span></b> {b}</p></div>')
S["mining"] = section("mining", num["mining"], "\n".join([title("Finding the rules", "Every rule comes from the 1,000 training rows. The test split is used only for scoring."), split_fig(),
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px 64px">' + "".join(stp(i + 1, a, b) for i, (a, b) in enumerate(steps)) + "</div>"]), NOTES["mining"])
def mcol(name, good, fk, meaning, example):
    return (f'<div style="flex:1;display:flex;flex-direction:column;gap:18px">'
            f'<div style="display:flex;gap:16px;align-items:baseline">{h3(name, INK, 40)}<p style="font-size:26px;color:{MUTED}">{good}</p></div>'
            f'<div style="background:{PANEL};border-radius:12px;padding:16px 32px">{formula(fk)}</div>'
            f'{p(meaning, 28, INK)}{p(example, 26, BODY, ";border-top:2px solid " + RULE + ";padding:16px 0 0 0")}</div>')
notation = p("For a rule “if A then b”: <i>c</i> is its confidence in the real test split, <i>ĉ</i> the same on the synthetic table, <i>w</i> the share of test rows matching A, <i>r</i> how common b is. Example: married → male, with <i>c</i> = 0.888, <i>w</i> = 0.459, <i>r</i> = 0.669.", 26, MUTED)
S["metrics1"] = section("metrics1", num["metrics1"], "\n".join([title("Measuring the damage: how far off, and which way"), notation,
    '<div style="display:flex;gap:72px">'
    + mcol("wMAE", "lower is better", "wmae", "The average error in rule strength. Rules about common situations weigh more.", "Errors 0.02 (<i>w</i> = 0.459) and 0.10 (<i>w</i> = 0.050) give (0.459 × 0.02 + 0.050 × 0.10) / 0.509 = <b>0.028</b>.")
    + mcol("Exaggeration", "0 is right", "exag", "Positive: associations come out too strong. Negative: too weak.", "Married → male is a positive association (0.888 > 0.669). A table at 0.950 gives <b>+0.062</b>; at 0.800, <b>−0.088</b>.")
    + "</div>"]), NOTES["metrics1"])
S["metrics2"] = section("metrics2", num["metrics2"], "\n".join([title("Measuring the damage: soft rules and their exceptions"),
    '<div style="display:flex;gap:72px">'
    + mcol("Hardening rate", "0% is right", "hard", "Soft rules are those true 70–97% of the time in real data. How many does the table make near-certain?", "3 of 10 soft rules pushed to 0.99 or more: <i>H</i> = <b>30%</b>.")
    + mcol("Exception retention", "1.0 is right", "er", "How many of the real exceptions to a soft rule survive in the table.", "11.2% of married people are not male. A table at 0.979 keeps 2.1%: <i>ER</i> = <b>0.19</b>.")
    + "</div>", p("Utility is measured as in ReTabSyn: mean AUROC of six classifiers trained on the table and tested on the real test split.", 26, MUTED)]), NOTES["metrics2"])
S["audit"] = section("audit", num["audit"], "\n".join([title("What ReTabSyn’s DPO does to the rules", "Utility rises a little. Rule strengths get about three times worse."), dumbbells()]), NOTES["audit"])
ex = [("Bank", D["bank"]["examples"][0]), ("Adult", D["adult"]["examples"][1]), ("Adult", D["adult"]["examples"][0])]
S["examples"] = section("examples", num["examples"], "\n".join([title("Three rules, as each model writes them"), rule_dots(ex, ["A", "B"])]), NOTES["examples"])
S["stagec"] = section("stagec", num["stagec"], "\n".join([title("Stage C: a second DPO stage that undoes the damage", "It uses only the training rows, through the targets, and B’s own samples."), stagec(),
    p("Why whole rows: part of B’s error is how many rows of each kind it writes. A pair that changes one value cannot change that mix. Our first version did exactly that and repaired nothing.")]), NOTES["stagec"])
def res_chart(d, ttl, lead, src):
    return section(f"{d}-chart", num[f"{d}-chart"], "\n".join([title(ttl, lead), results_chart(d)]), NOTES[f"{d}-chart"])
def rules_rows(d):
    rows = [["Seed", "Mined", "Validated", "Target", "Held-out", "Hard"]]
    for r in D[d]["rules"]: rows.append([str(r["seed"]), str(r["candidates"]), str(r["validated"]), str(r["target"]), str(r["heldout"]), str(r["hard"])])
    return rows
def side_rows(d):
    M = D[d]["metrics"]
    rows = [["Metric", "Real rows", "A", "B", "C"]]
    for n_, k, f in [("Hardening rate", "hardening", lambda v: f"{round(v*100)}%"), ("Exception retention", "retention", lambda v: f"{v:.2f}"),
                     ("Exaggeration", "exaggeration", lambda v: f"{v:+.3f}"), ("Utility (AUROC)", "utility", lambda v: f"{v:.3f}"),
                     ("Broken rows", "parse", lambda v: f"{v*100:.1f}%")]:
        rows.append([n_] + ["–" if any(v is None for v in M[m][k]) else f(mean(M[m][k])) for m in ("floor", "A", "B", "C")])
    return rows
def res_tables(d, ttl):
    return section(f"{d}-tables", num[f"{d}-tables"], "\n".join([title(ttl),
        '<div style="display:flex;gap:72px">'
        f'<div style="flex:1;display:flex;flex-direction:column;gap:20px">{h3("Rules found per seed", INK, 30)}{table(rules_rows(d), [12, 16, 22, 16, 20, 14])}'
        f'{p("Mined on 500 rows, validated on the other 500.", 24, MUTED)}</div>'
        f'<div style="flex:1;display:flex;flex-direction:column;gap:20px">{h3("Side effects, mean of 3 seeds", INK, 30)}{table(side_rows(d), [36, 19, 15, 15, 15], bold_col=4)}</div>'
        "</div>"]), NOTES[f"{d}-tables"])
S["adult-chart"] = res_chart("adult", "Adult: C repairs about half of B’s damage", "UCI Adult, 45,222 rows, target income over 50K. Test split 9,045 rows, 3 seeds.", "")
S["adult-tables"] = res_tables("adult", "Adult: rules found and side effects")
S["bank-chart"] = res_chart("bank", "Bank: half the damage repaired on target rules", "UCI Bank Marketing, 45,211 rows, target: subscribed. Test split 9,043 rows, 3 seeds.", "")
S["bank-tables"] = res_tables("bank", "Bank: rules found and side effects")
S["examples-c"] = section("examples-c", num["examples-c"], "\n".join([title("The same three rules after Stage C"), rule_dots(ex, ["A", "B", "C"])]), NOTES["examples-c"])
S["bands"] = section("bands", num["bands"], "\n".join([title("Most of the damage sits below confidence 0.8", "Target-rule wMAE by each rule’s confidence target, mean of 3 seeds. Stage C lowers both bands."), bands_chart()]), NOTES["bands"])
def repm(d, g):
    M = D[d]["metrics"]
    return round(mean([(M["B"][g][s] - M["C"][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]) * 100)
big = lambda v: f'<p style="font-size:84px;font-weight:700;line-height:1;letter-spacing:-2px;color:{BLUE};text-align:center">{v}</p>'
ch = lambda v: f'<p style="font-size:24px;color:{MUTED};text-align:center">{v}</p>'
rh = lambda v: f'<p style="font-size:30px;font-weight:700;color:{INK}">{v}</p>'
claim = lambda t, b: col(h3(t, INK, 32) + p(b, 26))
S["summary"] = section("summary", num["summary"], "\n".join([title("What we can claim"),
    '<div style="display:flex;gap:80px;align-items:start">'
    f'<div style="display:flex;flex-direction:column;gap:18px;width:660px">'
    f'<div style="display:grid;grid-template-columns:150px 1fr 1fr;gap:30px 20px;align-items:center;background:{PANEL};border-radius:16px;padding:44px 40px">'
    f'<div></div>{ch("target rules")}{ch("held-out rules")}{rh("Adult")}{big(str(repm("adult", "target")) + "%")}{big(str(repm("adult", "heldout")) + "%")}'
    f'{rh("Bank")}{big(str(repm("bank", "target")) + "%")}{big(str(repm("bank", "heldout")) + "%")}</div>'
    f'{p("Share of B’s damage repaired by Stage C, mean of 3 seeds", 24, MUTED)}</div>'
    '<div style="flex:1;display:flex;flex-direction:column;gap:28px">'
    + claim("DPO distorts rule strengths", "About 3× the wMAE of the model before DPO; 16% (Adult) and 27% (Bank) of soft rules made near-certain.")
    + claim("Stage C repairs about half", "On every seed of both datasets, giving up at most 0.012 AUROC.")
    + claim("Carry-over depends on the dataset", "Rules C never saw improve on Adult (39%) but barely on Bank (6%).")
    + "</div></div>"]), NOTES["summary"])
faq = [("Why not mine the full dataset?", "ReTabSyn targets small data: the generator sees 1,000 rows. The test split stays unseen because we score against it."),
       ("1,000 rows or all rows?", "Targets use the 1,000 training rows. Scores use the test split, about 9,000 rows."),
       ("Why from confidence 0.5, not 0.8?", "Most damage is below 0.8 (slide 16). C improves both bands."),
       ("Why split 500 / 500?", "A rule tested on the rows it was found in always looks real. The second half removes chance patterns."),
       ("What is the floor?", "The 1,000 real training rows scored against the test split: the error from sample size alone."),
       ("Does C see the test split?", "No. Mining, targets, pairs and tuning use the training rows only.")]
S["faq"] = section("faq", num["faq"], "\n".join([title("Questions to expect"),
    '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:44px 56px">' + "".join(col(h3(q, INK, 30) + p(a, 26)) for q, a in faq) + "</div>"]), NOTES["faq"])
S["next"] = section("next", num["next"], "\n".join([title("For the next meeting"),
    '<div style="display:flex;flex-direction:column;gap:0px;width:1200px">' + "".join(
        f'<p style="font-size:34px;line-height:1.4;color:{INK};border-top:2px solid {RULE};padding:26px 0 26px 0">{t}</p>' for t in
        ["How Stage C got here: the first version, why it failed, and the switch to whole-row pairs",
         "Tuning and controls, including a run with randomly chosen preferred rows",
         "More datasets, and why held-out rules improve on Adult but not on Bank"]) + "</div>"]), NOTES["next"])

for sid in order:
    assert sid in S, sid
    open(f"{ROOT}/project/slides/{sid}.html", "w").write(S[sid])
deck = json.load(open(f"{ROOT}/project/deck.json"))
deck["order"] = order
deck["faces"] = {}
deck["sections"] = {"s1": {"description": "Work update", "start": "cover"},
                    "s2": {"description": "The pipeline and our additions", "start": "pipe-orig"},
                    "s3": {"description": "How rules are found and measured", "start": "mining"},
                    "s4": {"description": "What ReTabSyn's DPO does to the rules", "start": "audit"},
                    "s5": {"description": "Stage C and results on Adult and Bank", "start": "stagec"},
                    "s6": {"description": "What we can claim, backup and next steps", "start": "summary"}}
json.dump(deck, open(f"{ROOT}/project/deck.json", "w"), ensure_ascii=False, indent=1)
for sid in order: print(sid, len(S[sid].encode()), S[sid].count("<"), end=" | ")
