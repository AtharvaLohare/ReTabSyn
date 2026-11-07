# "in numbers" pages: rule funnel per seed, column tags, side-effect dot chart
def funnel_html(d):
    R_ = D[d]["rules"]
    stages = [("Mined on 500 rows", "candidates", "f0"), ("Validated on the other 500", "validated", "f0"),
              ("Soft, de-duplicated", "soft_after_duplicate_removal", "f0"), ("Target rules", "target", "ft"),
              ("Held-out rules", "heldout", "fh"), ("Hard rules", "hard", "fx")]
    mx = max(r["candidates"] for r in R_)
    head = '<div class="frow fhead"><span></span>' + "".join(f"<span>Seed {r['seed']}</span>" for r in R_) + "</div>"
    rows = "".join('<div class="frow"><span class="flab">' + lab + "</span>" + "".join(
        f'<span class="fcell"><span class="fbar {cls}" style="width:{max(2, r[key] / mx * 100):.1f}%"></span><b>{r[key]}</b></span>' for r in R_) + "</div>"
        for lab, key, cls in stages)
    chips = "".join(f'<div class="chiprow"><span class="cs">Seed {r["seed"]}</span>'
                    + "".join(f'<span class="chip t">{c}</span>' for c in r["target_cols"])
                    + "".join(f'<span class="chip h">{c}</span>' for c in r["heldout_cols"]) + "</div>" for r in R_)
    return (f'<div class="npanel"><div class="nph">Rules found per seed</div><div class="funnel">{head}{rows}</div>'
            f'<div class="nph sub">Right-hand columns <span class="chip t">target rules</span><span class="chip h">held-out rules</span></div>{chips}</div>')

def side_svg(d):
    M = D[d]["metrics"]
    specs = [("Hardening rate", "hardening", "0%", lambda v: f"{round(v * 100)}%", (0, None)),
             ("Exception retention", "retention", "1.0", lambda v: f"{v:.2f}", (0, 1.05)),
             ("Exaggeration", "exaggeration", "0", lambda v: f"{v:+.3f}", (None, None)),
             ("Utility (mean AUROC)", "utility", "high", lambda v: f"{v:.3f}", (None, None)),
             ("Broken rows", "parse", "0%", lambda v: f"{v * 100:.1f}%", (0, None))]
    W, rowH, top = 1100, 92, 50
    H = top + len(specs) * rowH + 6
    x0, x1 = 300, 700
    col = {"A": AGREY, "B": ORANGE, "C": FF["BLUE"]}
    o = [FF["legend"]([("tick", INK, "real rows"), ("dot", AGREY, "A"), ("dot", ORANGE, "B"), ("dot", FF["BLUE"], "C")], y=16, gap=30)]
    for i, (name, key, good, fmt, (lo0, hi0)) in enumerate(specs):
        y = top + i * rowH + 44
        vals = {k: (None if any(v is None for v in M[k][key]) else mean(M[k][key])) for k in ("floor", "A", "B", "C")}
        pres = [v for v in vals.values() if v is not None]
        lo, hi = min(pres), max(pres); pad = (hi - lo) * 0.18 or 0.05
        lo = lo0 if lo0 is not None else lo - pad
        hi = hi0 if hi0 is not None else hi + pad
        if key == "exaggeration": lo, hi = min(lo, -0.01), hi
        X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
        if i: o.append(L(0, y - 48, W, y - 48, "#E5E8EC", 1.5))
        o.append(T(0, y - 4, name, 23, INK, weight=700)); o.append(T(0, y + 24, f"good: {good}", 19, MUTED))
        o.append(L(x0, y, x1, y, "#D0D5DC", 2))
        if key == "exaggeration": o.append(L(X(0), y - 16, X(0), y + 16, "#B9BFC7", 1.5, dash="3 3"))
        if vals["floor"] is not None: o.append(L(X(vals["floor"]), y - 20, X(vals["floor"]), y + 20, INK, 4))
        for k in ("A", "B", "C"):
            o.append(C(X(vals[k]), y, 11 if k != "C" else 12, col[k], "#FFFFFF"))
        tx = x1 + 40
        for k in ("floor", "A", "B", "C"):
            if vals[k] is None: continue
            if k == "floor": o.append(L(tx + 6, y - 11, tx + 6, y + 11, INK, 3))
            else: o.append(C(tx + 7, y, 7, col[k]))
            o.append(T(tx + 20, y + 8, fmt(vals[k]), 21, INK, weight=700 if k == "C" else 400)); tx += 96 if k != "floor" else 92
    return f'<svg role="img" aria-label="Side effects: real rows, A, B and C" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'

def numbers_html(d):
    return (f'<div class="numgrid">{funnel_html(d)}'
            f'<div class="npanel"><div class="nph">Side effects, mean of 3 seeds</div><div class="sidefx">{side_svg(d)}</div></div></div>')

NUM_CSS = """
.numgrid { display: grid; grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr); gap: 18px; align-items: stretch; }
.npanel { border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 14px 18px 16px; min-width: 0; background: #FFFFFF; }
.nph { font-family: var(--sans); font-size: 13.5px; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 700; color: var(--navy); margin-bottom: 10px; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.nph.sub { margin-top: 18px; border-top: 1px solid var(--hair); padding-top: 12px; }
.nph .chip { text-transform: none; letter-spacing: 0; font-weight: 600; }
.funnel { font-family: var(--sans); }
.frow { display: grid; grid-template-columns: 190px repeat(3, minmax(0, 1fr)); gap: 12px; align-items: center; padding: 5px 0; border-bottom: 1px dotted var(--rule); }
.frow:last-child { border-bottom: none; }
.fhead { font-size: 13.5px; font-weight: 700; color: var(--muted); border-bottom: 1px solid var(--rule); }
.flab { font-size: 15px; color: var(--ink2); }
.fcell { display: flex; align-items: center; gap: 8px; min-width: 0; }
.fbar { height: 12px; border-radius: 2px; background: #C9CED6; flex: none; max-width: 70%; }
.fbar.ft { background: var(--blue); } .fbar.fh { background: #8FA9CF; } .fbar.fx { background: #DDE1E6; }
.fcell b { font-size: 15.5px; font-variant-numeric: tabular-nums; }
.chiprow { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 6px 0; font-family: var(--sans); }
.chiprow .cs { font-size: 13.5px; font-weight: 700; color: var(--muted); width: 58px; }
.chip { font-family: var(--sans); font-size: 13.5px; padding: 2px 9px; border-radius: 99px; border: 1px solid var(--blue); }
.chip.t { background: var(--blue); color: #FFFFFF; }
.chip.h { background: #FFFFFF; color: var(--blue); }
.sidefx svg { display: block; width: 100%; height: auto; }
html.deck .sidefx svg { max-height: 520px; }
@media (max-width: 860px) { .numgrid { grid-template-columns: minmax(0, 1fr); } .frow { grid-template-columns: 120px repeat(3, minmax(0, 1fr)); } }
"""

# ---- plain, harmonised tables (the version in use)
def numbers_html2(d, n0):
    R_ = D[d]["rules"]; M = D[d]["metrics"]
    t1 = ("<table class='bk nt'><thead><tr><th class='l'>Seed</th><th>Mined</th><th>Validated</th><th>Hard</th><th>Soft, de-dup.</th><th>Target</th><th>Held-out</th></tr></thead><tbody>"
          + "".join(f"<tr><td class='l'>{r['seed']}</td><td>{r['candidates']}</td><td>{r['validated']}</td><td>{r['hard']}</td><td>{r['soft_after_duplicate_removal']}</td><td><b>{r['target']}</b></td><td><b>{r['heldout']}</b></td></tr>" for r in R_)
          + "</tbody></table>")
    t2 = ("<table class='bk nt'><thead><tr><th class='l'>Seed</th><th class='l'>Target rules</th><th class='l'>Held-out rules</th></tr></thead><tbody>"
          + "".join(f"<tr><td class='l'>{r['seed']}</td><td class='l'>{', '.join(r['target_cols'])}</td><td class='l'>{', '.join(r['heldout_cols'])}</td></tr>" for r in R_)
          + "</tbody></table>")
    spec = [("Hardening rate", "hardening", lambda v: f"{round(v * 100)}%", "0%"), ("Exception retention", "retention", lambda v: f"{v:.2f}", "1.0"),
            ("Exaggeration", "exaggeration", lambda v: f"{v:+.3f}", "0"), ("Utility (mean AUROC)", "utility", lambda v: f"{v:.3f}", "high"),
            ("Broken rows", "parse", lambda v: f"{v * 100:.1f}%", "0%")]
    rows = ""
    for name, k, f, good in spec:
        c = ["–" if any(v is None for v in M[m][k]) else f(mean(M[m][k])) for m in ("floor", "A", "B", "C")]
        rows += f"<tr><td class='l'>{name}</td><td>{c[0]}</td><td>{c[1]}</td><td>{c[2]}</td><td class='c'>{c[3]}</td><td class='l muted'>{good}</td></tr>"
    t3 = ("<table class='bk nt'><thead><tr><th class='l'>Metric</th><th>Real rows</th><th>A</th><th>B</th><th class='c'>C</th><th class='l'>Good value</th></tr></thead>"
          f"<tbody>{rows}</tbody></table>")
    return (f'<div class="numgrid2"><div class="ncol">'
            f'<div class="npanel"><div class="nph">Table {n0} · Rules found per seed</div><div class="tbl">{t1}</div>'
            f'<p class="nnote">Mined on 500 rows, validated on the other 500; soft rules de-duplicated, then split by right-hand column.</p></div>'
            f'<div class="npanel"><div class="nph">Table {n0 + 1} · Right-hand columns of the rules</div><div class="tbl">{t2}</div></div></div>'
            f'<div class="npanel"><div class="nph">Table {n0 + 2} · Side effects, mean of 3 seeds</div><div class="tbl">{t3}</div>'
            f'<p class="nnote">Real rows: the 1,000 training rows scored against the test split. A: before DPO. B: ReTabSyn’s DPO. C: Stage C.</p></div></div>')

NUM_CSS += """
.numgrid2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; align-items: stretch; }
.ncol { display: flex; flex-direction: column; gap: 20px; min-width: 0; }
.ncol .npanel { flex: 1; }
.numgrid2 .npanel { display: flex; flex-direction: column; }
.numgrid2 .tbl { margin: 0; }
table.bk.nt { font-size: 17px; }
table.bk.nt thead th { background: var(--panel); padding: 10px 12px; }
table.bk.nt td { padding: 10px 12px; }
table.bk.nt td.l { white-space: normal; line-height: 1.4; }
.nnote { font-family: var(--sans); font-size: 14px; color: var(--muted); margin: 10px 0 0; }
@media (max-width: 860px) { .numgrid2 { grid-template-columns: minmax(0, 1fr); } }
"""
