# result figures that build up step by step (loaded by page2.py into its namespace)
FF = G["F"]; bar, legend, STD, GRID, RULE, BLUE, BODY = FF["bar"], FF["legend"], FF["STD"], FF["GRID"], FF["RULE"], FF["BLUE"], FF["BODY"]
FILL = {"A": AGREY, "B": ORANGE, "C": BLUE}
def _grow(path): return path.replace("<path ", '<path class="grow" ', 1)
def _assemble(fid, label, W, H, base_parts, groups, fades, top):
    g = "".join(f'<g class="g{k}">{"".join(_grow(b) for b in groups[k])}<g class="fade">{"".join(fades.get(k, []))}</g></g>' for k in ("A", "B", "C"))
    return (f'<svg id="{fid}" data-step="1" role="img" aria-label="{label}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            + "".join(base_parts) + g + "".join(top) + "</svg>")

def results_anim(d, fid):
    W, H = 1664, 540
    M = D[d]["metrics"]
    allv = [v for k in ("floor", "A", "B", "C") for g in ("target", "heldout") for v in M[k][g]]
    ymax = -(-max(allv) * 1.12 // 0.05) * 0.05
    y0, ph = 150, 316; base = y0 + ph
    Y = lambda v: base - v / ymax * ph
    pw, bw, gap = 760, 34, 5; gw = pw / 4
    parts, top = [f'<defs>{G["marker"]("repair-" + fid, BLUE)}</defs>', legend(STD)], []
    groups, fades = {"A": [], "B": [], "C": []}, {"B": [], "C": []}
    t = 0.0
    while t <= ymax + 1e-9:
        parts.append(L(64, Y(t), W, Y(t), GRID, 1.5)); parts.append(T(50, Y(t) + 7, f"{t:.2f}", 20, MUTED, "end")); t += 0.05
    for pi, (g, head) in enumerate((("target", "Target rules"), ("heldout", "Held-out rules"))):
        x0 = 80 + pi * (pw + 64)
        rep = [(M["B"][g][s] - M["C"][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]
        parts.append(T(x0, 84, head, 26, INK, weight=700))
        fades["C"].append(T(x0 + len(head) * 14.2 + 14, 84, f"· {round(mean(rep) * 100)}% of B’s damage repaired", 26, INK, weight=700))
        fades["C"].append(T(x0, 116, "per seed: " + ", ".join(f"{round(r * 100)}%" for r in rep), 22, MUTED))
        parts.append(L(x0 + gw * 3, y0 - 10, x0 + gw * 3, base, RULE, 1.5))
        for gi in range(4):
            cx = x0 + gw * (gi + 0.5); bx0 = cx - (3 * bw + 2 * gap) / 2
            v = {k: (mean(M[k][g]) if gi == 3 else M[k][g][gi]) for k in ("floor", "A", "B", "C")}
            for j, k in enumerate(("A", "B", "C")):
                x = bx0 + j * (bw + gap)
                groups[k].append(bar(x, base, Y(v[k]), bw, FILL[k]))
                if gi == 3 and k != "A":
                    dy = 18 if (k == "B" and abs(v["B"] - v["C"]) < 0.012) else 0
                    fades[k].append(T(x + bw / 2, Y(v[k]) - 10 - dy, f"{v[k]:.3f}", 20, INK, "middle", 700))
            if gi == 3 and v["B"] - v["C"] > 0.008:
                xb, xc = bx0 + (bw + gap), bx0 + 2 * (bw + gap)
                ax = xc + bw + 12
                fades["C"].append(L(xb, Y(v["B"]), ax + 6, Y(v["B"]), "#8C939C", 1.5, dash="5 4"))
                fades["C"].append(L(ax, Y(v["B"]) + 3, ax, Y(v["C"]) - 3, BLUE, 2.5, "repair-" + fid))
            top.append(L(bx0 - 9, Y(v["floor"]), bx0 + 3 * bw + 2 * gap + 9, Y(v["floor"]), INK, 3))
            top.append(T(cx, base + 34, "Mean" if gi == 3 else f"Seed {gi}", 22, INK if gi == 3 else BODY, "middle", 700 if gi == 3 else 400))
        top.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    return _assemble(fid, f"{d}: target and held-out rule wMAE for A, B and C", W, H, parts, groups, fades, top)

def bands_anim(fid):
    W, H = 1664, 520
    vals = {d: {b: {k: mean(D[d]["bands"][b][k]) for k in ("floor", "A", "B", "C")} for b in ("< 0.8", ">= 0.8")} for d in ("adult", "bank")}
    topv = max(v for d in vals for b in vals[d] for v in vals[d][b].values())
    ymax = -(-topv * 1.15 // 0.05) * 0.05
    y0, ph = 110, 300; base = y0 + ph
    Y = lambda v: base - v / ymax * ph
    parts, top = [legend(STD)], []
    groups, fades = {"A": [], "B": [], "C": []}, {"B": [], "C": []}
    t = 0.0
    while t <= ymax + 1e-9:
        parts.append(L(64, Y(t), W, Y(t), GRID, 1.5)); parts.append(T(50, Y(t) + 7, f"{t:.2f}", 20, MUTED, "end")); t += 0.05
    bw, gap = 54, 6
    for pi, (d, name) in enumerate((("adult", "Adult"), ("bank", "Bank"))):
        x0, pw = 80 + pi * 824, 760
        parts.append(T(x0, 84, name, 26, INK, weight=700))
        for gi, (b, lab) in enumerate((("< 0.8", "confidence below 0.8"), (">= 0.8", "confidence 0.8 and above"))):
            cx = x0 + pw / 4 * (2 * gi + 1); bx0 = cx - (3 * bw + 2 * gap) / 2
            v = vals[d][b]
            for j, k in enumerate(("A", "B", "C")):
                x = bx0 + j * (bw + gap)
                groups[k].append(bar(x, base, Y(v[k]), bw, FILL[k]))
                if k != "A": fades[k].append(T(x + bw / 2, Y(v[k]) - 10, f"{v[k]:.3f}", 20, INK, "middle", 700))
            top.append(L(bx0 - 10, Y(v["floor"]), bx0 + 3 * bw + 2 * gap + 10, Y(v["floor"]), INK, 3))
            top.append(T(cx, base + 36, lab, 22, INK, "middle", 700))
            top.append(T(cx, base + 66, "rules per seed: " + ", ".join(str(x) for x in D[d]["bands"][b]["n"]), 20, MUTED, "middle"))
        top.append(L(x0, base, x0 + pw, base, "#A9AEB5", 1.5))
    return _assemble(fid, "Target-rule wMAE by confidence band", W, H, parts, groups, fades, top)

def rules_repair(items, fid):
    W, rowH, top = 1664, 160, 60
    H = top + len(items) * rowH + 30
    x0, x1 = 0, 1060
    X = lambda v: x0 + v * (x1 - x0)
    out = [legend([("tick", INK, "real data (test split)"), ("dot", AGREY, "A: before DPO"), ("dot", ORANGE, "B: ReTabSyn DPO"), ("dot", BLUE, "C: calibration DPO")]),
           T(1664, 24, "seed 0", 22, MUTED, "end")]
    for i, (ds, e) in enumerate(items):
        y = top + i * rowH
        rt = FF["rule_text"](e["rule"])
        out.append(T(0, y + 34, rt, 26, INK, weight=700)); out.append(T(len(rt) * 13.2 + 20, y + 34, ds, 22, MUTED))
        ay = y + 92
        for tt in (0, .25, .5, .75, 1): out.append(L(X(tt), ay - 22, X(tt), ay + 22, GRID, 1.5))
        out.append(L(x0, ay, x1, ay, RULE, 2))
        out.append(L(X(e["real_test"]), ay - 24, X(e["real_test"]), ay + 24, INK, 4))
        out.append(C(X(e["A"]), ay, 13, AGREY, "#FFFFFF")); out.append(C(X(e["B"]), ay, 13, ORANGE, "#FFFFFF"))
        tx = x1 + 60
        out.append(T(tx, ay + 9, "real", 22, MUTED)); out.append(T(tx + 50, ay + 9, f"{round(e['real_test'] * 100)}%", 26, INK, weight=700)); tx += 132
        out.append(C(tx + 9, ay, 9, AGREY)); out.append(T(tx + 26, ay + 9, f"{round(e['A'] * 100)}%", 26, INK, weight=700)); tx += 110
        out.append(C(tx + 9, ay, 9, ORANGE)); out.append(T(tx + 26, ay + 9, f"{round(e['B'] * 100)}%", 26, INK, weight=700)); tx += 110
        out.append(f'<g class="bm m{i + 1}"><g class="fade">{C(tx + 9, ay, 9, BLUE)}{T(tx + 26, ay + 9, str(round(e["C"] * 100)) + "%", 26, INK, weight=700)}</g>'
                   f'<circle class="slide" style="--dx:{X(e["B"]) - X(e["C"]):.1f}px" cx="{X(e["C"]):.1f}" cy="{ay}" r="13" fill="{BLUE}" stroke="#FFFFFF" stroke-width="3"/></g>')
    ly = top + len(items) * rowH + 10
    for tt in (0, .25, .5, .75, 1): out.append(T(X(tt), ly, f"{int(tt * 100)}%", 20, MUTED, "middle"))
    return f'<svg id="{fid}" data-step="1" role="img" aria-label="Three rules after Stage C" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">' + "".join(out) + "</svg>"

def walk_x(fid, n, svg_html, caption, labels, cls="", pre=""):
    btns = "".join(f'<button type="button" data-step="{i + 1}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>' for i, lab in enumerate(labels))
    return (f'<figure class="fig wide walkfig {cls}" data-walk="{fid}" tabindex="0" aria-label="Step-through figure">'
            f'<div class="walk"><div class="steps" role="group" aria-label="Steps">{btns}</div>'
            f'<button type="button" class="nav-btn prev">‹ Back</button><button type="button" class="nav-btn primary next">Next ›</button><span class="stepcount"></span></div>'
            f'<p class="stepnote"></p>{pre}<div class="sx">{svg_html}</div><figcaption><b>Figure {n}.</b> {caption}</figcaption></figure>')

def res_css():
    out = [".walkfig .grow { transform-box: fill-box; transform-origin: 50% 100%; transition: transform 0.75s cubic-bezier(0.2, 0.7, 0.2, 1); }",
           ".walkfig :is(.gB, .gC) > .fade { transition: opacity 0.4s ease 0.5s; }",
           ".walkfig .callout { transition: opacity 0.45s ease 0.4s; }"]
    for fid in ("res_adult", "res_bank", "bands_w"):
        out.append(f'#{fid}[data-step="1"] :is(.gB, .gC) .grow, #{fid}[data-step="2"] .gC .grow {{ transform: scaleY(0); }}')
        out.append(f'#{fid}[data-step="1"] :is(.gB, .gC) > .fade, #{fid}[data-step="2"] .gC > .fade {{ opacity: 0; transition-delay: 0s; }}')
        out.append(f'.walkfig[data-walk="{fid}"]:not([data-step="3"]) .callout {{ opacity: 0; transition-delay: 0s; }}')
    out.append('#rulesC[data-step="1"] :is(.m1, .m2, .m3) .fade, #rulesC[data-step="2"] :is(.m2, .m3) .fade, #rulesC[data-step="3"] .m3 .fade { opacity: 0; transition-delay: 0s; }')
    out.append('#rulesC[data-step="1"] :is(.m1, .m2, .m3) .slide, #rulesC[data-step="2"] :is(.m2, .m3) .slide, #rulesC[data-step="3"] .m3 .slide { opacity: 0; transform: translateX(var(--dx)); }')
    out.append("@media (prefers-reduced-motion: reduce) { .walkfig .grow, .walkfig .callout, .walkfig :is(.gB, .gC) > .fade { transition: none; } }")
    return "\n".join(out)

def res_notes():
    P = lambda v: f"{round(v * 100)}%"
    def chart_notes(d, name):
        M = D[d]["metrics"]
        rt = [(M["B"]["target"][s] - M["C"]["target"][s]) / (M["B"]["target"][s] - M["floor"]["target"][s]) for s in range(3)]
        rh = [(M["B"]["heldout"][s] - M["C"]["heldout"][s]) / (M["B"]["heldout"][s] - M["floor"]["heldout"][s]) for s in range(3)]
        return {"next": "Add next model ›", "done": "All three models shown", "notes": [
            f"The black line is the floor: the 1,000 real training rows scored against the test split. A (grey), before DPO, sits close to it: mean target-rule wMAE {mean(M['A']['target']):.3f} against {mean(M['floor']['target']):.3f}.",
            f"B (orange), after ReTabSyn’s DPO, sits far above the floor: {mean(M['B']['target']):.3f} on target rules and {mean(M['B']['heldout']):.3f} on held-out rules.",
            f"C (blue), our Stage C, brings target-rule wMAE down to {mean(M['C']['target']):.3f}: {P(mean(rt))} of B’s damage repaired ({', '.join(P(x) for x in rt)} by seed), and {P(mean(rh))} on held-out rules."]}
    bv = {d: {b: {k: mean(D[d]["bands"][b][k]) for k in ("floor", "A", "B", "C")} for b in ("< 0.8", ">= 0.8")} for d in ("adult", "bank")}
    r = [x[1] for x in ex]
    return {
     "res_adult": chart_notes("adult", "Adult"),
     "res_bank": chart_notes("bank", "Bank"),
     "bands_w": {"next": "Add next model ›", "done": "All three models shown", "notes": [
        "Target rules split by their confidence target: below 0.8, and 0.8 and above. A (grey) sits near the floor in every band.",
        f"B’s error is largest below 0.8: {bv['adult']['< 0.8']['B']:.3f} on Adult and {bv['bank']['< 0.8']['B']:.3f} on Bank, against {bv['adult']['>= 0.8']['B']:.3f} and {bv['bank']['>= 0.8']['B']:.3f} above it.",
        f"C lowers both bands on both datasets: below 0.8 to {bv['adult']['< 0.8']['C']:.3f} (Adult) and {bv['bank']['< 0.8']['C']:.3f} (Bank)."]},
     "rulesC": {"next": "Show the repair ›", "done": "All rules shown", "notes": [
        "The three rules after DPO: B (orange) sits far from real data (black tick) on all three.",
        f"{ex[0][0]}, education = primary → job = blue-collar: real {P(r[0]['real_test'])}, B {P(r[0]['B'])}, C {P(r[0]['C'])}.",
        f"{ex[1][0]}, divorced → female: real {P(r[1]['real_test'])}, B {P(r[1]['B'])}, C {P(r[1]['C'])}.",
        f"{ex[2][0]}, married → male: real {P(r[2]['real_test'])}, B {P(r[2]['B'])}, C {P(r[2]['C'])}. C moves it back up as well."]},
    }
