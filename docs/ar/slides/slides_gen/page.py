import re, json
SP = "/u/student/2023/es23btech11010/ReTabSyn/docs/ar/slides"
src = open(SP + "/slides_gen/gen3.py").read().split("# ---- slide frame")[0]
src = src.replace('FONT = "Arial, Helvetica, sans-serif"', 'FONT = "Source Sans 3, Helvetica Neue, Arial, sans-serif"')
src = src.replace('BG, PANEL, HEADROW = "#FAFAF9", "#F1F3F5", "#EEF0F2"', 'BG, PANEL, HEADROW = "#FFFFFF", "#F1F3F5", "#EEF0F2"')
F = {}
exec(src, F)
T, R, L, PL, C, svg, marker = F["T"], F["R"], F["L"], F["PL"], F["C"], F["svg"], F["marker"]
D, mean = F["D"], F["mean"]
INK, BODY, MUTED, BLUE, BLUE_T, ORANGE, AGREY = F["INK"], F["BODY"], F["MUTED"], F["BLUE"], F["BLUE_T"], F["ORANGE"], F["AGREY"]

# ---- pipeline with three layers for the step buttons
def pipeline_layers():
    X = lambda i: i * 236
    BW, BH = 206, 120
    R0, R1, R3 = 52, 268, 540
    lay = {1: [], 2: [], 3: [], 4: []}
    def box(layer, i, y, name, l1, l2, kind, pill=None):
        o = lay[layer]; x = X(i)
        if kind == "orig": o.append(R(x, y, BW, BH, "#FFFFFF", "#B9BFC7", 1.5, 10))
        elif kind == "hero": o.append(R(x, y, BW, BH, BLUE, BLUE, 1.5, 10))
        else: o.append(R(x, y, BW, BH, BLUE_T, BLUE, 1.5, 10))
        if pill: o.append(R(x + 14, y + 12, 26, 5, pill, rx=2.5))
        hero, cx = kind == "hero", x + BW / 2
        o.append(T(cx, y + 46, name, 24, "#FFFFFF" if hero else INK, "middle", 700))
        o.append(T(cx, y + 80, l1, 21, "#D6E2F3" if hero else BODY, "middle"))
        o.append(T(cx, y + 106, l2, 21, "#D6E2F3" if hero else BODY, "middle"))
    OA = "#9AA0A8"; cy1 = R1 + BH / 2
    o = lay[1]
    o.append(R(1062, 4, 22, 18, "#FFFFFF", "#B9BFC7", 1.5, 4)); o.append(T(1094, 20, "ReTabSyn as published", 22, BODY))
    for i in range(4): o.append(L(X(i) + BW, cy1, X(i + 1) - 2, cy1, OA, 1.75, "ao"))
    o.append(L(X(4) + BW, cy1, X(6) - 2, cy1, OA, 1.75, "ao"))
    box(1, 0, R1, "Full dataset", "Adult 45,222 rows", "Bank 45,211 rows", "orig")
    box(1, 1, R1, "Training rows", "1,000 per seed", "seeds 0, 1 and 2", "orig")
    box(1, 2, R1, "SMOTE", "+5,000 rows,", "interpolated", "orig")
    box(1, 3, R1, "A · GReaT", "GPT-2 fine-tuned", "on rows as text", "orig", pill=AGREY)
    box(1, 4, R1, "B · ReTabSyn DPO", "prefers real rows", "over edited copies", "orig", pill=ORANGE)
    box(1, 6, R1, "Synthetic table", "10,000 rows", "per model and seed", "orig")
    o = lay[2]
    o.append(R(1356, 4, 22, 18, BLUE_T, BLUE, 1.5, 4)); o.append(T(1388, 20, "added in this work", 22, BODY))
    cy0 = R0 + BH / 2
    for i in (1, 2, 3): o.append(L(X(i) + BW, cy0, X(i + 1) - 2, cy0, BLUE, 1.75, "ab"))
    box(2, 1, R0, "Mine", "FP-growth on", "500 training rows", "ours")
    box(2, 2, R0, "Validate", "Fisher + Holm on", "the other 500 rows", "ours")
    box(2, 3, R0, "Set targets", "confidence of each", "rule on 1,000 rows", "ours")
    box(2, 4, R0, "Rule sets", "target, held-out", "and hard rules", "ours")
    xm1 = X(1) + BW / 2
    o.append(L(xm1, R1, xm1, R0 + BH + 2, BLUE, 1.75, "ab")); o.append(T(xm1 + 12, (R0 + BH + R1) / 2 + 7, "split 500 / 500", 21, BLUE))
    o = lay[3]
    box(3, 0, R3, "Test split", "20% of the data,", "used only to score", "ours")
    ax, aw = X(1), X(6) + BW - X(1)
    o.append(R(ax, R3, aw, BH, BLUE_T, BLUE, 1.5, 10))
    o.append(T(ax + aw / 2, R3 + 46, "Audit: score every table against the test split", 24, INK, "middle", 700))
    o.append(T(ax + aw / 2, R3 + 80, "rule metrics: wMAE, exaggeration, hardening rate, exception retention", 21, BODY, "middle"))
    o.append(T(ax + aw / 2, R3 + 106, "utility: mean AUROC of six classifiers trained on the table, as in ReTabSyn", 21, BODY, "middle"))
    x0c = X(0) + BW / 2; mid = (R1 + BH + R3) / 2 + 7
    o.append(L(x0c, R1 + BH, x0c, R3 - 2, BLUE, 1.75, "ab")); o.append(T(x0c + 12, mid, "20% held out", 21, BLUE))
    o.append(L(X(0) + BW, R3 + BH / 2, X(1) - 2, R3 + BH / 2, BLUE, 1.75, "ab"))
    o.append(L(xm1, R1 + BH, xm1, R3 - 2, BLUE, 1.75, "ab")); o.append(T(xm1 + 12, mid, "real rows = floor", 21, BLUE))
    for i in (3, 4): o.append(L(X(i) + BW / 2, R1 + BH, X(i) + BW / 2, R3 - 2, BLUE, 1.75, "ab"))
    o.append(T(X(3) + BW / 2 + 12, mid, "10,000 rows each", 21, BLUE))
    o.append(PL(f"{X(4) + BW},{R0 + 26} 1650,{R0 + 26} 1650,{R3 + BH / 2} {X(6) + BW + 2},{R3 + BH / 2}", BLUE, 1.75, "ab"))
    o.append(T(1638, mid, "mined rules", 21, BLUE, "end"))
    o = lay[4]
    xc = X(5) + BW / 2
    o.append(PL(f"{X(4) + BW},{R0 + 78} {xc},{R0 + 78} {xc},{R1 - 2}", BLUE, 1.75, "ab"))
    o.append(T(xc + 12, (R0 + BH + R1) / 2 + 7, "targets", 21, BLUE))
    o.append(L(X(4) + BW, cy1, X(5) - 2, cy1, BLUE, 1.75, "ab"))
    box(4, 5, R1, "C · Calibration", "DPO from B; pairs", "of B’s own rows", "hero", pill="#FFFFFF")
    o.append(L(xc, R1 + BH, xc, R3 - 2, BLUE, 1.75, "ab"))
    body = "".join(f'<g class="layer l{k}">' + "".join(v) + "</g>" for k, v in lay.items())
    return (f'<svg id="arch" data-step="1" role="img" aria-label="ReTabSyn pipeline with rule mining, the audit and Stage C added" '
            f'viewBox="0 0 1664 {R3 + BH + 6}" xmlns="http://www.w3.org/2000/svg"><defs>{marker("ao", OA)}{marker("ab", BLUE)}</defs>{body}</svg>')

def dumbbells_anim():
    W, H = 1664, 600
    specs = [("utility", "Utility (mean AUROC)", "higher is better", (0.6, 0.85), [0.6, 0.7, 0.8], lambda v: f"{v:.3f}"),
             ("target", "Rule error (target-rule wMAE)", "lower is better", (0, 0.16), [0, 0.05, 0.1, 0.15], lambda v: f"{v:.3f}"),
             ("hardening", "Hardening rate", "lower is better", (0, 0.3), [0, 0.1, 0.2, 0.3], lambda v: f"{round(v*100)}%"),
             ("retention", "Exception retention", "1.0 is right", (0, 1.05), [0, 0.5, 1.0], lambda v: f"{v:.2f}")]
    out = [F["legend"]([("dot", AGREY, "A: before DPO"), ("dot", ORANGE, "B: ReTabSyn DPO"), ("tick", INK, "real data")]),
           T(1664, 24, "means of 3 seeds", 22, MUTED, "end")]
    for k, (key, title, sub, dom, ticks, fmt) in enumerate(specs):
        ox, oy = (k % 2) * 864, 64 + (k // 2) * 272
        out.append(T(ox, oy + 26, title, 26, INK, weight=700)); out.append(T(ox + len(title) * 13.5 + 14, oy + 26, sub, 22, MUTED))
        x0, x1 = ox + 100, ox + 580
        X = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
        for t in ticks:
            out.append(L(X(t), oy + 56, X(t), oy + 210, F["GRID"], 1.5)); out.append(T(X(t), oy + 240, fmt(t), 20, MUTED, "middle"))
        for j, (d, name) in enumerate((("adult", "Adult"), ("bank", "Bank"))):
            y = oy + 96 + j * 74
            m = D[d]["metrics"]; a, b, r = mean(m["A"][key]), mean(m["B"][key]), mean(m["floor"][key])
            out.append(T(ox, y + 8, name, 22, INK))
            out.append(L(X(r), y - 18, X(r), y + 18, INK, 4))
            out.append(C(X(a), y, 11, AGREY, "#FFFFFF"))
            out.append(T(x1 + 30, y + 8, fmt(a), 22, INK))
            out.append(f'<g class="bm m{k + 1}"><g class="fade">{L(X(a), y, X(b), y, "#D3D7DC", 4, cap="round")}{T(x1 + 30 + len(fmt(a)) * 12 + 8, y + 8, "→  " + fmt(b), 22, INK, weight=700)}</g>'
                       f'<circle class="slide" style="--dx:{X(a) - X(b):.1f}px" cx="{X(b):.1f}" cy="{y}" r="11" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="3"/></g>')
    return f'<svg id="dmg" data-step="1" role="img" aria-label="Before and after ReTabSyn\'s DPO on four measures" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">' + "".join(out) + "</svg>"

def rule_dots_anim(items):
    W, rowH, top = 1664, 160, 60
    H = top + len(items) * rowH + 30
    x0, x1 = 0, 1060
    X = lambda v: x0 + v * (x1 - x0)
    out = [F["legend"]([("tick", INK, "real data (test split)"), ("dot", AGREY, "A: before DPO"), ("dot", ORANGE, "B: ReTabSyn DPO")]), T(1664, 24, "seed 0", 22, MUTED, "end")]
    for i, (ds, e) in enumerate(items):
        y = top + i * rowH
        rt = F["rule_text"](e["rule"])
        out.append(T(0, y + 34, rt, 26, INK, weight=700)); out.append(T(len(rt) * 13.2 + 20, y + 34, ds, 22, MUTED))
        ay = y + 92
        for t in (0, .25, .5, .75, 1): out.append(L(X(t), ay - 22, X(t), ay + 22, F["GRID"], 1.5))
        out.append(L(x0, ay, x1, ay, F["RULE"], 2))
        out.append(L(X(e["real_test"]), ay - 24, X(e["real_test"]), ay + 24, INK, 4))
        out.append(C(X(e["A"]), ay, 13, AGREY, "#FFFFFF"))
        tx = x1 + 70
        out.append(T(tx, ay + 9, "real", 22, MUTED)); out.append(T(tx + 50, ay + 9, f"{round(e['real_test']*100)}%", 26, INK, weight=700))
        tx += 140
        out.append(C(tx + 9, ay, 9, AGREY)); out.append(T(tx + 26, ay + 9, f"{round(e['A']*100)}%", 26, INK, weight=700))
        tx += 116
        out.append(f'<g class="bm m{i + 1}"><g class="fade">{C(tx + 9, ay, 9, ORANGE)}{T(tx + 26, ay + 9, str(round(e["B"]*100)) + "%", 26, INK, weight=700)}</g>'
                   f'<circle class="slide" style="--dx:{X(e["A"]) - X(e["B"]):.1f}px" cx="{X(e["B"]):.1f}" cy="{ay}" r="13" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="3"/></g>')
    ly = top + len(items) * rowH + 10
    for t in (0, .25, .5, .75, 1): out.append(T(X(t), ly, f"{int(t*100)}%", 20, MUTED, "middle"))
    return f'<svg id="rules5" data-step="1" role="img" aria-label="Three rules before and after ReTabSyn\'s DPO" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">' + "".join(out) + "</svg>"

def walkfig(fid, n, svg_html, caption, labels, bleed=False):
    btns = "".join(f'<button type="button" data-step="{i + 1}" aria-pressed="{"true" if i == 0 else "false"}">{i + 1}. {lab}</button>' for i, lab in enumerate(labels))
    return (f'<figure class="fig wide walkfig{" bleed" if bleed else ""}" data-walk="{fid}" tabindex="0" aria-label="Step-through figure; the left and right arrow keys move between steps">'
            f'<div class="walk"><div class="steps" role="group" aria-label="Steps">{btns}</div>'
            f'<button type="button" class="nav-btn prev">‹ Back</button><button type="button" class="nav-btn primary next">Next ›</button><span class="stepcount"></span></div>'
            f'<p class="stepnote"></p><div class="sx">{svg_html}</div><figcaption><b>Figure {n}.</b> {caption}</figcaption></figure>')

def strip_size(s):  # responsive: drop fixed width/height on the root svg
    return re.sub(r'^<svg aria-label="([^"]*)" width="\d+" height="\d+"', r'<svg role="img" aria-label="\1"', s)
ex = [("Bank", D["bank"]["examples"][0]), ("Adult", D["adult"]["examples"][1]), ("Adult", D["adult"]["examples"][0])]
FIG = {
 "pipe": pipeline_layers(),
 "split": strip_size(F["split_fig"]()),
 "dumb": strip_size(F["dumbbells"]()),
 "ex_ab": strip_size(F["rule_dots"](ex, ["A", "B"])),
 "stagec": strip_size(F["stagec"]()),
 "adult": strip_size(F["results_chart"]("adult")),
 "bank": strip_size(F["results_chart"]("bank")),
 "ex_abc": strip_size(F["rule_dots"](ex, ["A", "B", "C"])),
 "bands": strip_size(F["bands_chart"]()),
}

def rep_(d, g):
    M = D[d]["metrics"]
    return [(M["B"][g][s] - M["C"][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]
pct = lambda v: f"{round(v*100)}%"
def m_(d, k, g): return mean(D[d]["metrics"][k][g])

def rules_table(d, n):
    rows = "".join(f"<tr><td>{r['seed']}</td><td>{r['candidates']}</td><td>{r['validated']}</td><td>{r['hard']}</td><td>{r['soft_after_duplicate_removal']}</td><td><b>{r['target']}</b></td><td><b>{r['heldout']}</b></td></tr>" for r in D[d]["rules"])
    cols = "".join(f"<tr><td>{r['seed']}</td><td class='l'>{', '.join(r['target_cols'])}</td><td class='l'>{', '.join(r['heldout_cols'])}</td></tr>" for r in D[d]["rules"])
    return (f'<div class="tbl"><table class="bk"><caption><b>Table {n}.</b> Rules found per seed. Candidates are mined on 500 rows and validated on the other 500; soft rules are de-duplicated, then split by right-hand column.</caption>'
            f"<thead><tr><th>Seed</th><th>Mined</th><th>Validated</th><th>Hard</th><th>Soft, de-duplicated</th><th>Target</th><th>Held-out</th></tr></thead><tbody>{rows}</tbody></table></div>"
            f'<div class="tbl"><table class="bk small"><thead><tr><th>Seed</th><th class="l">Right-hand columns of target rules</th><th class="l">Right-hand columns of held-out rules</th></tr></thead><tbody>{cols}</tbody></table></div>')
def side_table(d, n):
    M = D[d]["metrics"]
    spec = [("Hardening rate", "hardening", lambda v: f"{round(v*100)}%", "0%"), ("Exception retention", "retention", lambda v: f"{v:.2f}", "1.0"),
            ("Exaggeration", "exaggeration", lambda v: f"{v:+.3f}", "0"), ("Utility (mean AUROC)", "utility", lambda v: f"{v:.3f}", "high"),
            ("Broken rows (parse failures)", "parse", lambda v: f"{v*100:.1f}%", "0%")]
    rows = ""
    for name, k, f, good in spec:
        cells = ["–" if any(v is None for v in M[m][k]) else f(mean(M[m][k])) for m in ("floor", "A", "B", "C")]
        rows += f"<tr><td class='l'>{name}</td><td>{cells[0]}</td><td>{cells[1]}</td><td>{cells[2]}</td><td class='c'>{cells[3]}</td><td class='l muted'>{good}</td></tr>"
    return (f'<div class="tbl"><table class="bk"><caption><b>Table {n}.</b> Side effects, mean of 3 seeds.</caption>'
            f"<thead><tr><th class='l'>Metric</th><th>Real rows</th><th>A</th><th>B</th><th class='c'>C</th><th class='l'>Good value</th></tr></thead><tbody>{rows}</tbody></table></div>")

def fig(n, key, cap, extra=""):
    return f'<figure class="fig wide"{extra}><div class="sx">{FIG[key]}</div><figcaption><b>Figure {n}.</b> {cap}</figcaption></figure>'

def walk_notes():
    m = lambda d, k, key: mean(D[d]["metrics"][k][key])
    P = lambda v: f"{round(v*100)}%"
    e = {(ds, i): x for i, (ds, x) in enumerate(ex)}
    r1, r2, r3 = ex[0][1], ex[1][1], ex[2][1]
    return {
     "arch": {"next": "Add next stage ›", "done": "All stages shown", "notes": [
        "ReTabSyn as published. GReaT (A) is fine-tuned on the training rows plus SMOTE rows; its DPO stage (B) then prefers each real row over a copy with its label or one column perturbed. B’s samples are the output.",
        "We mine association rules on the same 1,000 training rows: find them on one half, confirm them on the other, and set each rule’s target confidence on all 1,000 rows.",
        "An audit scores every table, and the real training rows as a floor, against a held-out test split. This is where B’s damage to the rules shows up.",
        "Stage C sits between B and the output. It starts from B, keeps a frozen copy of B as reference, and uses the rule targets to build its preference pairs."]},
     "dmg": {"next": "Show next measure ›", "done": "All measures shown", "notes": [
        "Before DPO: model A (grey) sits close to real data (black tick) on every measure.",
        f"Utility: DPO raises mean AUROC a little, {m('adult','A','utility'):.3f} → {m('adult','B','utility'):.3f} on Adult and {m('bank','A','utility'):.3f} → {m('bank','B','utility'):.3f} on Bank. This is ReTabSyn’s claim, and it holds.",
        f"Rule error: target-rule wMAE roughly triples, {m('adult','A','target'):.3f} → {m('adult','B','target'):.3f} on Adult and {m('bank','A','target'):.3f} → {m('bank','B','target'):.3f} on Bank.",
        f"Hardening: {P(m('adult','B','hardening'))} (Adult) and {P(m('bank','B','hardening'))} (Bank) of soft rules become near-certain. Before DPO, none did.",
        f"Exceptions: retention falls from {m('adult','A','retention'):.2f} to {m('adult','B','retention'):.2f} on Adult and from {m('bank','A','retention'):.2f} to {m('bank','B','retention'):.2f} on Bank, where about three in four real exceptions disappear."]},
     "rules5": {"next": "Show next rule ›", "done": "All rules shown", "notes": [
        "Real data (black tick) and model A (grey) for three rules from seed 0. A stays close to real data on all three.",
        f"{ex[0][0]}, education = primary → job = blue-collar: {P(r1['real_test'])} in real data, {P(r1['B'])} after DPO.",
        f"{ex[1][0]}, divorced → female: {P(r2['real_test'])} in real data, {P(r2['B'])} after DPO.",
        f"{ex[2][0]}, married → male: DPO pulls it down, from {P(r3['real_test'])} in real data to {P(r3['B'])}. The damage goes both ways."]},
    }

ra, rh_a, rb, rh_b = rep_("adult", "target"), rep_("adult", "heldout"), rep_("bank", "target"), rep_("bank", "heldout")
html = open(SP + "/slides_gen/page_template.html").read()
vals = {
 "FIG2": fig(2, "split", "How one seed’s data is used (Adult; Bank: pool 36,168 rows, test split 9,043). Only the 1,000 training rows are used to find rules, set targets and train Stage C."),
 "FIG1": walkfig("arch", 1, FIG["pipe"], "Grey boxes are ReTabSyn as published; blue boxes are added in this work. Stage C starts from B, keeps a frozen copy of B as its DPO reference, and learns only from the training rows (through the rule targets) and from B’s own samples. The test split is read only by the audit.", ["ReTabSyn", "+ Rule mining", "+ Audit", "+ Stage C"], bleed=True),
 "FIG3": walkfig("dmg", 3, dumbbells_anim(), "Model A (before DPO) against model B (ReTabSyn’s DPO), means of 3 seeds, with real data as a black tick. Utility rises slightly; every rule measure gets worse.", ["Before DPO", "Utility", "Rule error", "Hardening", "Exceptions"]),
 "FIG4": walkfig("rules5", 4, rule_dots_anim(ex), "Three rules from seed 0, as each table writes them. A stays close to real data; B pushes two rules past 90% and pulls one down to 70%.", ["Before DPO", "Rule 1", "Rule 2", "Rule 3"]),
 "WALK_NOTES": json.dumps(walk_notes(), ensure_ascii=False),
 "FIG3_OLD": fig(3, "dumb", "Model A (before DPO) against model B (ReTabSyn’s DPO), means of 3 seeds, with the value for real data as a black tick. Utility rises slightly; every rule metric gets worse."),
 "FIG4_OLD": fig(4, "ex_ab", "Three rules from seed 0, as each table writes them. Model A stays close to real data; B pushes two rules up past 90% and pulls one down to 70%."),
 "FIG5": fig(5, "stagec", "Stage C in four steps. It reads only the training rows, through the targets, and B’s own samples."),
 "FIG6": fig(6, "adult", f"Adult: wMAE of target and held-out rules per seed and their mean. The black line is the floor, the 1,000 real training rows. C repairs {pct(mean(ra))} of B’s damage on target rules and {pct(mean(rh_a))} on held-out rules."),
 "FIG7": fig(7, "bank", f"Bank: same layout as Figure 6. C repairs {pct(mean(rb))} of B’s damage on target rules and {pct(mean(rh_b))} on held-out rules."),
 "FIG8": fig(8, "ex_abc", "The three rules of Figure 4, now with Stage C. C moves each rule most of the way back toward real data."),
 "FIG9": fig(9, "bands", "Target-rule wMAE split by each rule’s confidence target, mean of 3 seeds. B’s error is largest below 0.8 on both datasets; C lowers both bands."),
 "T1": rules_table("adult", 1), "T2": side_table("adult", 2), "T3": rules_table("bank", 3), "T4": side_table("bank", 4),
 "ADULT_SEEDS": ", ".join(pct(x) for x in ra), "BANK_SEEDS": ", ".join(pct(x) for x in rb),
}
for k, v in vals.items():
    if k.endswith("_OLD"): continue
    assert "{{" + k + "}}" in html, k
    html = html.replace("{{" + k + "}}", v)
assert "{{" not in html
open(SP + "/deck/retabsyn_rule_calibration.html", "w").write(html)
print(len(html))
