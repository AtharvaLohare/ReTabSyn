import json, re
SP = "/u/student/2023/es23btech11010/ReTabSyn/docs/ar/slides"
G = {}
exec(open(SP + "/slides_gen/page.py").read().split('ra, rh_a, rb, rh_b = rep_("adult", "target")')[0], G)
PARTS = json.load(open(SP + "/slides_gen/parts.json"))
D, mean, T, L, C = G["D"], G["mean"], G["T"], G["L"], G["C"]
INK, MUTED, AGREY, ORANGE = G["INK"], G["MUTED"], G["AGREY"], G["ORANGE"]
fig, walkfig, ex = G["fig"], G["walkfig"], G["ex"]

def rep_(d, g):
    M = D[d]["metrics"]
    return [(M["B"][g][s] - M["C"][g][s]) / (M["B"][g][s] - M["floor"][g][s]) for s in range(3)]
pct = lambda v: f"{round(v * 100)}%"
m_ = lambda d, k, key: mean(D[d]["metrics"][k][key])

# ---- pipeline: clickable stages
pipe = G["pipeline_layers"]()
for layer, target in (("l2", "mining"), ("l3", "audit"), ("l4", "stagec")):
    pipe = pipe.replace(f'<g class="layer {layer}">', f'<g class="layer {layer} goto" data-goto="{target}" role="link" aria-label="Go to the {target} section">', 1)
FIG1 = walkfig("arch", 1, pipe, "Grey boxes are ReTabSyn as published; blue boxes are added in this work. Click a blue stage, or a button below, to open its section.",
               ["ReTabSyn", "+ Rule mining", "+ Audit", "+ Stage C"], bleed=True)
FIG1 = FIG1.replace('class="fig wide walkfig bleed"', 'class="fig wide walkfig bleed tall"')

# ---- the four measures, one panel each
SPECS = [("utility", "Utility", "mean AUROC", "higher is better", (0.6, 0.85), [0.6, 0.7, 0.8], lambda v: f"{v:.3f}", "rises a little"),
         ("target", "Rule error", "target-rule wMAE", "lower is better", (0, 0.16), [0, 0.05, 0.1, 0.15], lambda v: f"{v:.3f}", "roughly triples"),
         ("hardening", "Hardening rate", "soft rules made near-certain", "lower is better", (0, 0.3), [0, 0.1, 0.2, 0.3], lambda v: f"{round(v * 100)}%", "from none to many"),
         ("retention", "Exception retention", "real exceptions kept", "1.0 is right", (0, 1.05), [0, 0.5, 1.0], lambda v: f"{v:.2f}", "most exceptions disappear")]
def panel(k, spec):
    key, name, what, good, dom, ticks, fmt, gist = spec
    W, H = 820, 236
    x0, x1 = 110, 560
    X = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
    o = []
    for t in ticks:
        o.append(L(X(t), 34, X(t), 196, "#ECEEF0", 1.5)); o.append(T(X(t), 226, fmt(t), 20, MUTED, "middle"))
    for j, (d, nm) in enumerate((("adult", "Adult"), ("bank", "Bank"))):
        y = 76 + j * 84
        a, b, r = m_(d, "A", key), m_(d, "B", key), m_(d, "floor", key)
        o.append(T(0, y + 8, nm, 24, INK, weight=700))
        o.append(L(X(r), y - 20, X(r), y + 20, INK, 4))
        o.append(L(X(a), y, X(b), y, "#D3D7DC", 4, cap="round"))
        o.append(C(X(a), y, 12, AGREY, "#FFFFFF"))
        o.append(f'<circle class="slide" style="--dx:{X(a) - X(b):.1f}px" cx="{X(b):.1f}" cy="{y}" r="12" fill="{ORANGE}" stroke="#FFFFFF" stroke-width="3"/>')
        o.append(T(600, y + 8, fmt(a), 24, MUTED)); o.append(T(600 + len(fmt(a)) * 13 + 12, y + 8, "→ " + fmt(b), 24, INK, weight=700))
    svg = f'<svg role="img" aria-label="{name}: before and after DPO" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(o)}</svg>'
    return (f'<div class="mp mp{k}"><div class="ph">{k}. {name}</div><div class="mbody">'
            f'<div class="mhd"><span><b>{k}. {name}</b> <span class="muted">· {what}</span></span><span class="good">{good}</span></div>'
            f'{svg}<p class="gist">DPO: {gist}.</p></div></div>')
FIG3 = ('<figure class="fig wide walkfig" data-walk="dmg4" tabindex="0" aria-label="Step-through figure; the left and right arrow keys move between steps">'
        '<div class="walk"><div class="steps" role="group" aria-label="Steps">'
        + "".join(f'<button type="button" data-step="{i + 1}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>' for i, lab in enumerate(["Start", "1. Utility", "2. Rule error", "3. Hardening", "4. Exceptions"]))
        + '</div><button type="button" class="nav-btn prev">‹ Back</button><button type="button" class="nav-btn primary next">Next ›</button><span class="stepcount"></span></div>'
        '<p class="stepnote"></p>'
        '<div class="legend sans"><span><i class="dot" style="background:#B3B8BF"></i>A: before DPO</span><span><i class="dot" style="background:#C4663A"></i>B: ReTabSyn DPO</span><span><i class="tick"></i>real data</span><span class="muted">means of 3 seeds</span></div>'
        f'<div class="mgrid" id="dmg4" data-step="1">{"".join(panel(k + 1, s) for k, s in enumerate(SPECS))}</div>'
        '<figcaption><b>Figure 3.</b> What ReTabSyn’s DPO stage does, one measure at a time: model A (before DPO, grey) against model B (after DPO, orange), with real data as a black tick.</figcaption></figure>')
SELS = [f'#dmg4[data-step="{step}"] .mp{k}' for step in range(1, 5) for k in range(step, 5)]
HIDE = "\n".join(",".join(x + suf for x in SELS) + " {" + decl + "}" for suf, decl in (
    ("", "border-style: dashed; background: #FFFFFF;"), (" .ph", "opacity: 1;"),
    (" .mbody", "opacity: 0; transform: scale(0.97);"), (" .slide", "transform: translateX(var(--dx)); transition-delay: 0s;")))

notes = G["walk_notes"]()
dn = notes["dmg"]["notes"]
notes["dmg4"] = {"next": "Show next measure ›", "done": "All four shown", "notes": [
    "Four measures, one at a time. Grey is model A before DPO, orange is model B after it, and the black tick is real data."] + dn[1:]}
FIG4 = walkfig("rules5", 4, G["rule_dots_anim"](ex), "Three rules from seed 0, as each table writes them. A stays close to real data; B pushes two rules past 90% and pulls one down to 70%.",
               ["Before DPO", "Rule 1", "Rule 2", "Rule 3"]).replace('class="fig wide walkfig"', 'class="fig wide walkfig short"')

exec(open(SP + "/slides_gen/res_anim.py").read())
exec(open(SP + "/slides_gen/numbers.py").read())
STAGEC_CSS = """
.tbtns { display: flex; flex-wrap: wrap; gap: 8px; }
html.deck .fig.xshort svg { max-height: 230px; }
.fig.xshort svg { max-height: 30vh; }
.cgrid { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 16px; align-items: stretch; margin-top: 4px; }
.ccol { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.cbox { border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 12px 16px 14px; background: #FFFFFF; min-width: 0; }
.cgrid .remark { font-size: 16px; padding: 10px 16px; }
.prompt { font-family: var(--sans); font-size: 15px; display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.prompt code { background: var(--panel); border: 1px solid var(--hair); border-radius: 4px; padding: 2px 8px; font-size: 14px; }
.prow { font-family: var(--sans); font-size: 14.5px; border: 1px solid var(--rule); border-left: 4px solid #C3C8CF; border-radius: 4px; padding: 8px 12px; margin-bottom: 8px; display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: baseline; }
.prow.pref { border-left-color: var(--blue); background: var(--blue-t); }
.tag { font-family: var(--sans); font-size: 12.5px; font-weight: 700; letter-spacing: 0.04em; color: var(--navy); text-transform: uppercase; width: 100%; }
.prompt .tag { width: auto; }
.prow:not(.pref) .tag { color: var(--muted); }
.kv i { font-style: normal; color: var(--muted); margin-right: 3px; }
.more { color: var(--muted); }
dl.sets { margin: 0; display: grid; gap: 0; font-family: var(--sans); font-size: 15px; }
dl.sets div { display: grid; grid-template-columns: 110px minmax(0, 1fr); gap: 10px; padding: 6px 0; border-bottom: 1px dotted var(--rule); }
dl.sets div:last-child { border-bottom: none; }
dl.sets dt { font-weight: 700; color: var(--ink); }
dl.sets dd { margin: 0; color: var(--ink2); }
@media (max-width: 860px) { .cgrid { grid-template-columns: minmax(0, 1fr); } }
"""
def btn_pipe(step, focus): return f'<button type="button" class="pipe-btn" data-pipe-step="{step}" data-focus="{focus}">Show in pipeline</button>'
def title(n, text, step=None, focus=None, lead=None, extra=""):
    b = (btn_pipe(step, focus) if step else "") + extra
    b = f'<div class="tbtns">{b}</div>' if b else ""
    l = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="ptitle"><h2><span class="n">{n}</span>{text}</h2>{b}</div>{l}'

ra, rh_a, rb, rh_b = rep_("adult", "target"), rep_("adult", "heldout"), rep_("bank", "target"), rep_("bank", "heldout")
def callout(t, h, ts):
    return (f'<div class="callout"><div><span class="big">{pct(mean(t))}</span><span>of B’s damage repaired on target rules<br><span class="muted">per seed {", ".join(pct(x) for x in ts)}</span></span></div>'
            f'<div><span class="big{" low" if mean(h) < 0.2 else ""}">{pct(mean(h))}</span><span>on held-out rules,<br><span class="muted">which Stage C never sees</span></span></div></div>')

pages = []
def page(pid, label, body, cls=""):
    pages.append((pid, label, body, cls))

page("title", "Title", f'''<div class="titlepage">
  <div class="tp-kicker">Progress review</div>
  <h1>Calibrating the association rules that ReTabSyn’s DPO stage distorts</h1>
  <div class="tp-rule"></div>
  <div class="tp-meta"><b>Atharva Lohare</b><span>29 October 2026</span></div>
</div>''', "titlep")

page("update", "Work update", title("1", "Work update") + '''<ol class="timeline">
  <li><div class="when">Earlier</div><div class="what"><b>Functional dependencies with DPO: stopped</b><span>An FD has to hold across pairs of rows; a DPO preference pair edits one row at a time, so it cannot enforce one across a table.</span></div></li>
  <li class="now"><div class="when">Pivot · this work</div><div class="what"><b>Association-rule confidence in ReTabSyn</b>
    <ol class="abc">
      <li><span><b>Rule mining in the pipeline.</b> We added a stage that mines association rules, and their confidence targets, from the training rows. <a href="#mining" data-goto="mining">Section 3</a></span></li>
      <li><span><b>An audit of published ReTabSyn.</b> We defined four rule metrics and audited ReTabSyn on Adult and Bank, to check whether its DPO stage damages the rules, and so whether calibration is needed at all. <a href="#audit" data-goto="audit">Section 4</a></span></li>
      <li><span><b>Stage C.</b> The rules were damaged, so we designed a second DPO stage that repairs them, and ran the experiments. <a href="#stagec" data-goto="stagec">Section 5</a></span></li>
    </ol></div></li>
  <li><div class="when">Sync-up</div><div class="what"><b>Discussion with Srijith</b><span>His approach to preserving FDs.</span></div></li>
</ol>''')

page("pipeline", "2 · The pipeline", title("2", "The pipeline and our additions",
     lead="ReTabSyn’s two stages run unchanged. We add rule mining, an audit against a held-out test split, and Stage C between B and the output.")
     + FIG1 + '''<div class="jump"><span class="muted sans">Open a section:</span>
  <button type="button" class="go-btn" data-goto="mining">3. Rule mining ›</button>
  <button type="button" class="go-btn" data-goto="audit">4. Audit ›</button>
  <button type="button" class="go-btn" data-goto="stagec">5. Stage C ›</button></div>''', "pipep")

page("mining", "3 · Rule mining", title("3", "Rule mining", 2, "mining",
     lead="Every rule, and every target Stage C trains toward, comes from the 1,000 training rows a seed receives. The test split stays unseen until scoring.")
     + fig(2, "split", "How one seed’s data is used (Adult; Bank: pool 36,168 rows, test split 9,043).").replace('class="fig wide"', 'class="fig wide short"')
     + PARTS["proc"].replace('<div class="proc">', '<div class="proc two">').replace(
        "<b>De-duplicate</b> soft rules whose rows overlap more than 80% with a kept rule on the same right-hand side.",
        "<b>Remove near-duplicates:</b> when two soft rules predict the same value and cover mostly the same rows (over 80% overlap), keep only one."))

page("audit", "4 · Audit", title("4", "Audit: what we measure", 3, "audit",
     lead="Does ReTabSyn’s DPO stage damage the rules? We compare each rule’s confidence in a synthetic table with the real test split, using four metrics.")
     + PARTS["notation"] + PARTS["defs"]
     + '<p class="muted small">Utility is measured as in ReTabSyn: mean AUROC of six classifiers trained on the synthetic table and tested on the real test split.</p>')

page("audit-dpo", "4 · Audit", title("4.1", "Audit: what DPO did", 3, "audit",
     lead="Model A is GReaT before DPO; model B is ReTabSyn after DPO. Same seeds, same training rows.") + FIG3)

page("audit-rules", "4 · Audit", title("4.2", "Audit: the damage, rule by rule", 3, "audit", extra='<button type="button" class="go-btn" data-goto="res-rules">Same rules after Stage C · 5.3 ›</button>') + FIG4
     + '''<div class="conclude"><div><b class="sans">Conclusion.</b> On both datasets ReTabSyn’s DPO raises utility a little but makes the rules worse: about three times the rule error, soft rules hardened, real exceptions erased. AUROC cannot see this, because it only ranks. So the rules need repairing.</div>
  <button type="button" class="go-btn primary" data-goto="stagec">5. A stage that repairs them ›</button></div>''')

_ex = {e["rule"]: e for e in D["adult"]["examples"]}["{marital-status=Married-civ-spouse} -> {sex=Male}"]
_b, _t = _ex["B"], _ex["t_train"]
RAKE_HTML = f"""<div class="rake">
  <div class="rake-text">
    <div class="nph">How the weights are found: raking</div>
    <p>Raking gives each of B’s 30,000 rows a weight so that, counting weighted rows, every target rule holds as often as in the 1,000 training rows.</p>
    <ol class="rk">
      <li>Start with a weight of 1 on every row.</li>
      <li>Take one rule. Among the rows it covers, scale the weights up or down until the weighted share matches the rule’s target.</li>
      <li>Do this for every target rule, round after round, until they all match at once.</li>
    </ol>
    <p class="nnote">Rows B writes too often end up with weights below 1; rows it writes too rarely, above 1.</p>
  </div>
  <div class="rake-ex">
    <div class="nph">One rule, Adult seed 0: married → male</div>
    <div class="rbar-lab">B’s table, before weighting</div>
    <div class="rbar"><span class="seg m" style="width:{_b * 100:.1f}%">male {round(_b * 100)}%</span><span class="seg f" style="width:{(1 - _b) * 100:.1f}%">female {round((1 - _b) * 100)}%</span></div>
    <div class="rbar-lab">After weighting, matching the training rows</div>
    <div class="rbar"><span class="seg m" style="width:{_t * 100:.1f}%">male {round(_t * 100)}%</span><span class="seg f" style="width:{(1 - _t) * 100:.1f}%">{round((1 - _t) * 100)}%</span></div>
    <p class="nnote">Married men get weights above 1 and married women below 1. In real data the rule holds 89% of the time.</p>
  </div>
</div>"""
RAKE_CSS = """
.rake { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 18px; border: 1px solid var(--rule); border-top: 3px solid var(--navy); border-radius: 4px; padding: 14px 18px 16px; background: #FFFFFF; }
.rake p { font-size: 17px; margin: 0 0 8px; }
ol.rk { margin: 0 0 6px; padding: 0; list-style: none; counter-reset: rk; display: grid; gap: 4px; }
ol.rk li { counter-increment: rk; display: grid; grid-template-columns: 26px minmax(0, 1fr); font-size: 16.5px; }
ol.rk li::before { content: counter(rk); font-family: var(--sans); font-weight: 700; color: var(--navy); }
.rake-ex { border-left: 1px solid var(--hair); padding-left: 18px; min-width: 0; }
.rbar-lab { font-family: var(--sans); font-size: 14.5px; color: var(--ink2); margin: 10px 0 4px; }
.rbar { display: flex; height: 34px; border: 1px solid var(--rule); border-radius: 4px; overflow: hidden; font-family: var(--sans); font-size: 14.5px; font-weight: 700; }
.rbar .seg { display: flex; align-items: center; padding: 0 10px; white-space: nowrap; overflow: hidden; }
.rbar .seg.m { background: var(--blue); color: #FFFFFF; }
.rbar .seg.f { background: var(--panel); color: var(--ink2); justify-content: flex-end; }
@media (max-width: 860px) { .rake { grid-template-columns: minmax(0, 1fr); } .rake-ex { border-left: none; padding-left: 0; } }
"""

page("stagec", "5 · Stage C", title("5", "Stage C: a second DPO stage to undo the damage", 4, "stagec",
     lead="Stage C sits between B and the output. It continues training B with DPO, using only the training rows, through the rule targets, and B’s own samples.")
     + fig(5, "stagec", "Stage C in four steps.")
     + RAKE_HTML)

page("res-adult", "5 · Stage C results", title("5.1", "Results: Adult",
     lead="UCI Adult: 45,222 rows, target income above 50K, test split 9,045 rows, 3 seeds.")
     + walk_x("res_adult", 6, results_anim("adult", "res_adult"), "Adult: wMAE of target and held-out rules per seed and their mean. The black line is the floor, the 1,000 real training rows.", ["Floor and A", "+ B (ReTabSyn DPO)", "+ C (Stage C)"], "short"))
page("res-adult-t", "5 · Stage C results", title("5.1", "Results: Adult, in numbers") + numbers_html2("adult", 1))
page("res-bank", "5 · Stage C results", title("5.2", "Results: Bank Marketing",
     lead="UCI Bank Marketing: 45,211 rows, target whether the client subscribed, test split 9,043 rows, 3 seeds; <i>duration</i> is dropped because it is known only after the call.")
     + walk_x("res_bank", 7, results_anim("bank", "res_bank"), "Bank: same layout as Figure 6. Held-out rules barely move: even reweighting B’s rows so every target rule matches exactly leaves them where B put them.", ["Floor and A", "+ B (ReTabSyn DPO)", "+ C (Stage C)"], "short"))
page("res-bank-t", "5 · Stage C results", title("5.2", "Results: Bank, in numbers") + numbers_html2("bank", 4))
page("res-rules", "5 · Stage C results", title("5.3", "The same three rules after Stage C", extra='<button type="button" class="go-btn" data-goto="audit-rules">‹ The damage, rule by rule · 4.2</button>')
     + walk_x("rulesC", 8, rules_repair(ex, "rulesC"), "The three rules of Figure 4 after DPO, then with Stage C (blue): C moves each rule most of the way back toward real data.", ["After DPO", "Rule 1", "Rule 2", "Rule 3"], "short"))
page("res-bands", "5 · Stage C results", title("5.4", "By confidence band",
     lead="We mine from confidence 0.5 and report rules below and above 0.8 separately. Most of the damage sits below 0.8; Stage C lowers both bands.")
     + walk_x("bands_w", 9, bands_anim("bands_w"), "Target-rule wMAE by each rule’s confidence target, mean of 3 seeds.", ["Floor and A", "+ B (ReTabSyn DPO)", "+ C (Stage C)"], "short"))
page("summary", "6 · What we can claim", title("6", "What we can claim") + PARTS["claims"])
NEXT = """<ol class="next">
  <li><span><b>Stage C in detail.</b> How it was built: the first version and why it failed, the switch to whole-row pairs, and the controls.</span></li>
  <li><span><b>Hyperparameter tuning.</b> A wider search for Stage C than the small grid used so far (learning rate and epochs).</span></li>
  <li><span><b>More datasets.</b> Run the same audit and Stage C beyond Adult and Bank.</span></li>
  <li><span><b>More tweaks to the pipeline.</b> Changes that could close the rest of the gap, and the held-out rules on Bank.</span></li>
</ol>"""
page("next", "7 · Next meeting", title("7", "For the next meeting") + NEXT)

N = len(pages)
RUN = "Calibrating ReTabSyn’s association rules · Progress review"
body = []
for i, (pid, label, b, cls) in enumerate(pages, 1):
    head = "" if pid == "title" else f'<div class="run"><span>{RUN}</span><span>{label}</span></div>'
    foot = "" if pid == "title" else f'<div class="pfoot">{i} / {N}</div>'
    body.append(f'<div class="frame"><article class="page {cls}" id="{pid}" data-label="{label}">{head}<div class="pcontent"><div class="inner">{b}</div></div>{foot}</article></div>')

tpl = open(SP + "/slides_gen/page2_template.html").read()
out = (tpl.replace("{{HEAD}}", PARTS["head"]).replace("{{PAGES}}", "\n".join(body))
          .replace("{{WALK_NOTES}}", json.dumps({**notes, **res_notes()}, ensure_ascii=False)).replace("{{DMG_HIDE}}", HIDE + "\n" + res_css() + NUM_CSS + STAGEC_CSS + RAKE_CSS))
assert "{{" not in out
open(SP + "/deck/retabsyn_rule_calibration.html", "w").write(out)
print(N, "pages", len(out))
