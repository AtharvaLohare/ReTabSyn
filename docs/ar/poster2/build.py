"""Build the A1 poster as one HTML page (poster.html); render.py prints it to PDF and PNG.

Every number comes from poster_data.json (collect.py, ACTUAL runs) or from the run files
read below; nothing is typed in by hand. Figures are inline SVG drawn here, maths is MathML.

Run from the repo root:  python docs/ar/poster2/build.py
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "poster_data.json").read_text())
DS, SUM, CNT = D["datasets"], D["summary"], D["counts"]

# ------------------------------------------------------------------ facts from run files
def score(d, label):
    f = ROOT / "runs" / d / "phase1" / "scores" / label
    assert (f / "DONE").exists(), f
    return json.loads((f / "score.json").read_text())


EX_RULE = "{marital-status=Divorced} -> {sex=Female}"
ex = next(r for r in DS[0]["seeds"][0]["rules"] if r["rule"] == EX_RULE)          # Adult, seed 0
pstats = json.loads((ROOT / "runs/adult/phase2/s0/C_greedy20/pair_stats.json").read_text())
pairs = [json.loads(l) for l in open(ROOT / "runs/adult/phase2/s0/C_greedy20/pairs.jsonl")]
ex_pair = next(p for p in pairs if p["prompt"] == "age is 44,"
               and "marital-status is Divorced" in p["chosen"] and "marital-status is Divorced" in p["rejected"]
               and "sex is Male" in p["chosen"] and "sex is Female" in p["rejected"])
sep_before = score("adult", "B_model_s0_quirk1")["sampling"]["parse_failure_rate"]
sep_after = score("adult", "B_model_s0")["sampling"]["parse_failure_rate"]
N_POOL, N_PAIRS = pstats["pool_rows"], pstats["joint"]["n_pairs"]
def field(row, col):
    return row.split(f"{col} is ")[1].split(",")[0]


_rules0 = {r["rule"]: r for r in DS[0]["seeds"][0]["rules"]}
EX_RULES = [("divorced \u2192 female", _rules0[EX_RULE]),
            ("married \u2192 male", _rules0["{marital-status=Married-civ-spouse} -> {sex=Male}"]),
            ("unmarried \u2192 female", _rules0["{relationship=Unmarried} -> {sex=Female}"])]
import csv
with open(ROOT / "runs/adult/phase2/s0/pool/samples.csv") as fh:
    _div = [r["sex"] for r in csv.DictReader(fh) if r["marital-status"] == "Divorced"]
POOL_DIV_N, POOL_DIV_F = len(_div), sum(v == "Female" for v in _div) / len(_div)
_lam = next(l for l in pstats["rake"]["lambdas"] if l["rule"] == EX_RULE)
assert not _lam["stuck"] and pstats["joint"]["raking_max_deviation_not_stuck"] < 1e-3
RAKED_DIV_F = _lam["target"]            # raking meets every non-stuck target to within 1e-4
N_KEEP = pstats["rule_selection"]["top_k"]
CAP = pstats["settings"]["pairs"]["lam_cap"]
BETA_C, LAM_C = pstats["settings"]["loss"]["beta"], pstats["settings"]["loss"]["lambda_reg"]


# ------------------------------------------------------------------ number formatting
def minus(s):
    return s.replace("-", "−")


def pct(x, d=0):
    return minus(f"{100 * x:.{d}f}%")


def num(x, d=3):
    return minus(f"{x:.{d}f}")


def signed(x, d=3):
    return minus(f"{x:+.{d}f}")


def rng(vals, f):
    a, b = f(min(vals)), f(max(vals))
    if min(vals) < 0:
        return f"{a} to {b}"
    if a.endswith("%") and b.endswith("%"):
        a = a[:-1]
    return f"{a}⁠–⁠{b}"


ratio = [s["E_B"] / s["E_floor"] for s in SUM]
all_rules = [n for s in SUM for n in s["n_rules"]]
dauc_rl = [s["auroc_B"] - s["auroc_A"] for s in SUM]
dauc_c = [s["auroc_C"] - s["auroc_B"] for s in SUM]
exc_removed = 1 - (1 - ex["B"]) / (1 - ex["real"])
F = dict(
    ratio=rng(ratio, lambda v: f"{v:.1f}"), ratio_run=rng(CNT["B_above_floor_x"], lambda v: f"{v:.1f}"),
    hard_B=rng([s["hardening_B"] for s in SUM], pct), exc_B=rng([s["exceptions_B"] for s in SUM], pct),
    exc_F=rng([s["exceptions_floor"] for s in SUM], pct), dauc_rl=f"{signed(min(dauc_rl))} to {signed(max(dauc_rl))}",
    M=f"{min(all_rules)}–{max(all_rules)}", repair=rng([s["repair"] for s in SUM], pct),
    repair_mean=pct(CNT["repair_mean"]), held=rng([s["repair_held"] for s in SUM], pct),
    auc_c=f"{max(abs(v) for v in dauc_c):.3f}", runs=CNT["runs"], c_below=CNT["C_below_B"],
    hard_down=sum(s["hardening_C"] < s["hardening_B"] for s in SUM), n_ds=len(SUM),
    bad_down=CNT["C_malformed_below_B"], exc_up=CNT["C_exc_above_B"],
)
assert F["c_below"] == F["runs"] and F["hard_down"] == F["n_ds"]

# ------------------------------------------------------------------ style constants
PT = 25.4 / 72                                       # mm per point
INK, INK2, MUTED, RULE, HAIR, PANEL = "#1B1F24", "#4A515A", "#7A818B", "#C3C9D1", "#E4E7EB", "#F4F5F7"
NAVY, OR, OR_T, BL, BL_T, GREY = "#1F3A68", "#C4663A", "#F5E2D7", "#1F5BAA", "#E5EDF8", "#8E959E"
SANS, SERIF = "Source Sans 3", "Source Serif 4"


# ------------------------------------------------------------------ SVG
class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def add(self, s):
        self.el.append(s)

    def text(self, x, y, t, size=13, weight=400, color=INK, anchor="start", family=SANS, italic=False,
             base="auto", rotate=None, spacing=None):
        tr = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate is not None else ""
        ls = f' letter-spacing="{spacing}"' if spacing else ""
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="\'{family}\'" font-size="{size * PT:.3f}" '
                 f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}" dominant-baseline="{base}"{st}{ls}{tr}>{t}</text>')

    def line(self, x1, y1, x2, y2, color=INK, w=0.3, dash=None, cap="butt", marker=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{w}" '
                 f'stroke-linecap="{cap}"{d}{m}/>')

    def path(self, d, color=INK, w=0.3, fill="none", dash=None, marker=None, join="round"):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        self.add(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="{fill}" stroke-linejoin="{join}" '
                 f'stroke-linecap="round"{ds}{m}/>')

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=0.3, rx=0, dash=None, opacity=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{ds}{op}/>')

    def circle(self, cx, cy, r, fill=INK, stroke="none", sw=0.3, opacity=None):
        op = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{op}/>')

    def render(self, label):
        defs = "".join(
            f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="8.6" refY="5" markerUnits="userSpaceOnUse" '
            f'markerWidth="2.9" markerHeight="2.9" orient="auto"><path d="M0,0.6 L10,5 L0,9.4 z" fill="{c}"/></marker>'
            for k, c in (("g", "#6F7680"), ("b", BL), ("k", INK)))
        return (f'<svg role="img" aria-label="{label}" viewBox="0 0 {self.w} {self.h}" width="{self.w}mm" '
                f'height="{self.h}mm" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{"".join(self.el)}</svg>')


def pi_sym(sub, size):
    """italic pi with an upright subscript, for SVG text"""
    return (f'<tspan font-family="\'STIX Two Math\'" font-style="italic">π</tspan>'
            f'<tspan font-size="{size * PT * 0.68:.3f}" dy="{size * PT * 0.22:.3f}">{sub}</tspan>')


# ------------------------------------------------------------------ figure 1: one relationship
def fig_example(w=272):
    s = SVG(w, 37)
    lab, bh, gap, top = 33, 10.5, 4.5, 7.5
    bw = w - lab - 1
    s.text(lab, 4.4, "Divorced adults in the Adult census table (seed 0): share recorded as women", 14, color=INK2)
    rows = [("Real rows", ex["real"], "#30353D", "#E3E5E8"), ("ReTabSyn", ex["B"], OR, OR_T)]
    for i, (name, v, c, t) in enumerate(rows):
        y = top + i * (bh + gap)
        s.text(lab - 3, y + bh / 2, name, 16, 600, INK, "end", base="central")
        s.rect(lab, y, bw * v, bh, fill=c)
        s.rect(lab + bw * v, y, bw * (1 - v), bh, fill=t)
        s.text(lab + 3, y + bh / 2, f"women {pct(v)}", 15, 600, "#FFFFFF", base="central")
        s.text(lab + bw * v + 2.5, y + bh / 2, f"men {pct(1 - v)}", 14, 400, INK2, base="central")
    xr = lab + bw * ex["real"]
    s.line(xr, top - 1.6, xr, top + 2 * bh + gap + 1.6, INK, 0.35, dash="1.2 0.9")
    return s.render("Share of divorced adults recorded as women: real rows against ReTabSyn")


# ------------------------------------------------------------------ figure 2: the damage
def binned(x, y, lo=0.2, step=0.1, min_n=12):
    xs, ys = [], []
    for a in np.arange(lo, 1.0, step):
        m = (x >= a) & (x < a + step + (1e-9 if a + step >= 1 else 0))
        if m.sum() >= min_n:
            xs.append(x[m].mean()); ys.append(y[m].mean())
    return xs, ys


def fig_damage(w=386):
    yl, gap = 17.5, 7.5
    P = (w - yl - 3 * gap - 0.5) / 4
    top, h = 9, 9 + P + 16
    s = SVG(w, h)
    lo, hi_y = 0.2, 1.035
    for i, (ds, sm) in enumerate(zip(DS, SUM)):
        x0 = yl + i * (P + gap)
        X = lambda v: x0 + (v - lo) / (1 - lo) * P
        Y = lambda v: top + P - (v - lo) / (hi_y - lo) * P
        R = [r for sd in ds["seeds"] for r in sd["rules"] if r["B"] is not None and r["floor"] is not None]
        real = np.array([r["real"] for r in R]); B = np.array([r["B"] for r in R]); Fl = np.array([r["floor"] for r in R])
        s.rect(X(lo), Y(hi_y), P, Y(0.99) - Y(hi_y), fill=OR_T)
        for t in (0.2, 0.4, 0.6, 0.8, 1.0):
            s.line(X(t), Y(lo), X(t), Y(hi_y), HAIR, 0.22)
            s.line(X(lo), Y(t), X(1.0), Y(t), HAIR, 0.22)
            s.text(X(t), Y(lo) + 5.2, "1" if t == 1 else f"{t:.1f}", 12.5, color=INK2, anchor="middle")
            if i == 0:
                s.text(X(lo) - 1.8, Y(t), "1" if t == 1 else f"{t:.1f}", 12.5, color=INK2, anchor="end", base="central")
        s.line(X(lo), Y(lo), X(1.0), Y(1.0), INK2, 0.3)
        for a, b in zip(real, np.minimum(B, 1.0)):
            s.circle(X(a), Y(b), 0.52, OR, opacity=0.30)
        fx, fy = binned(real, Fl)
        bx, by = binned(real, B)
        s.path("M" + " L".join(f"{X(a):.2f},{Y(b):.2f}" for a, b in zip(fx, fy)), INK, 0.55, dash="1.7 1.0")
        s.path("M" + " L".join(f"{X(a):.2f},{Y(b):.2f}" for a, b in zip(bx, by)), OR, 0.85)
        for a, b in zip(bx, by):
            s.circle(X(a), Y(b), 0.95, OR, "#FFFFFF", 0.35)
        s.line(X(lo), Y(lo), X(1.0), Y(lo), RULE, 0.3)
        s.line(X(lo), Y(lo), X(lo), Y(hi_y), RULE, 0.3)
        s.text(x0, 5.6, ds["name"], 17, 700, INK)
        s.text(x0 + P, 5.6, f"{len(R)} relationships", 12.5, color=MUTED, anchor="end")
        s.text(X(1.0) - 2, Y(lo) - 11.5, f"{sm['E_B'] / sm['E_floor']:.1f}×", 27, 700, OR, "end")
        s.text(X(1.0) - 2, Y(lo) - 5.0, "error of the real rows", 11.5, color=INK2, anchor="end")
        if i == 0:
            s.text(X(lo) + 1.6, (Y(hi_y) + Y(0.99)) / 2, "written as “always” (≥ 0.99)", 11.5, 600, OR,
                   base="central")
            s.text(X(0.265), Y(0.222), "faithful: y = x", 11.5, color=INK2, rotate=-43.2)
    s.text(yl + (w - yl) / 2, h - 1.2, "Real strength of the relationship, measured on sealed real test rows", 15,
           color=INK2, anchor="middle")
    s.text(4.2, top + P / 2, "Strength in the synthetic table", 15, color=INK2, anchor="middle", rotate=-90)
    return s.render("Real strength against ReTabSyn's strength, one panel per dataset")


# ------------------------------------------------------------------ figure 3: architecture
def fig_arch(w=558, h=106):
    """Method figure: ReTabSyn as given, then the four CalibTabSyn steps, followed on one Adult relationship."""
    s = SVG(w, h)
    PY, PH = 10, 94                        # panel top and height
    MIDY = PY + PH / 2

    def t(x, y, parts, size=12.5, anchor="start", base="auto"):
        """one line of SVG text built from (text, weight, colour, italic) parts"""
        spans = []
        for txt, wt, col in parts:
            spans.append(f'<tspan font-weight="{wt}" fill="{col}">{txt}</tspan>')
        s.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="\'{SANS}\'" font-size="{size * PT:.3f}" text-anchor="{anchor}" '
              f'dominant-baseline="{base}">{"".join(spans)}</text>')

    def panel(x, pw, tag, title, ours):
        s.rect(x, PY, pw, PH, fill="#FFFFFF", stroke=BL if ours else GREY, sw=0.5 if ours else 0.35, rx=2.4)
        s.text(x + 5, PY + 7.4, tag, 11, 700, BL if ours else MUTED, spacing="0.5")
        s.text(x + 5, PY + 14.6, title, 16, 600, INK)
        s.line(x + 5, PY + 18, x + pw - 5, PY + 18, HAIR, 0.3)

    def bar(x, y, bw, bh, frac, col, tint, left, right=None, inside_col="#FFFFFF"):
        s.rect(x, y, bw * frac, bh, fill=col)
        s.rect(x + bw * frac, y, bw * (1 - frac), bh, fill=tint)
        s.text(x + 2, y + bh / 2 + 0.2, left, 12, 600, inside_col, base="central")
        if right:
            s.text(x + bw * frac + 2, y + bh / 2 + 0.2, right, 12, 400, INK2, base="central")

    def arrow(x1, x2, color):
        s.path(f"M{x1:.2f},{MIDY} H{x2:.2f}", {"g": "#6F7680", "b": BL}[color], 0.55, marker=f"ah-{color}")

    def pi(sub_, size=13, col=INK):
        return (f'<tspan font-family="\'STIX Two Math\'" font-style="italic" fill="{col}">π</tspan>'
                f'<tspan font-size="{size * PT * 0.68:.3f}" dy="{size * PT * 0.22:.3f}" fill="{col}">{sub_}</tspan>'
                f'<tspan dy="{-size * PT * 0.22:.3f}"> </tspan>')

    # groups
    s.rect(100, 0, w - 100, h, fill="#F5F8FC", rx=3)
    s.text(2, 5.6, "GIVEN", 11.5, 700, MUTED, spacing="0.6")
    s.text(105, 5.6, "CALIBTABSYN STAGE (THIS WORK)", 11.5, 700, BL, spacing="0.6")

    # panel 0: ReTabSyn, as released
    x0, w0 = 0, 96
    panel(x0, w0, "AS RELEASED†", "ReTabSyn [2]", False)
    bx, bw_ = x0 + 7, w0 - 14
    f = 3.2
    s.path(f"M{bx},{PY + 23} H{bx + bw_ - f} L{bx + bw_},{PY + 23 + f} V{PY + 35} H{bx} Z", INK2, 0.3, fill=PANEL)
    s.text(bx + bw_ / 2, PY + 29.2, "1,000 real + 5,000 SMOTE rows", 12, 400, INK, "middle", base="central")
    s.path(f"M{bx + bw_ / 2},{PY + 35.4} V{PY + 41.2}", "#6F7680", 0.45, marker="ah-g")
    s.rect(bx, PY + 41.8, bw_, 12, fill="#FFFFFF", stroke=GREY, sw=0.35, rx=1.6)
    s.add(f'<text x="{bx + bw_ / 2:.2f}" y="{PY + 48:.2f}" font-family="\'{SANS}\'" font-size="{12 * PT:.3f}" fill="{INK}" '
          f'text-anchor="middle" dominant-baseline="central">GReaT, GPT-2 on rows as text  {pi("A", 12)}</text>')
    s.path(f"M{bx + 14},{PY + 54.2} V{PY + 63.2}", "#6F7680", 0.45, marker="ah-g")
    t(bx + 18, PY + 58, [("DPO on real vs. edited", 400, INK2)], 11.5)
    t(bx + 18, PY + 62.4, [("rows, loss (4)", 400, INK2)], 11.5)
    s.rect(bx, PY + 63.8, bw_, 12, fill="#FFFFFF", stroke=OR, sw=0.45, rx=1.6)
    s.add(f'<text x="{bx + bw_ / 2:.2f}" y="{PY + 70:.2f}" font-family="\'{SANS}\'" font-size="{12.5 * PT:.3f}" fill="{INK}" '
          f'text-anchor="middle" dominant-baseline="central"><tspan font-weight="600">ReTabSyn model</tspan>  {pi("B", 12.5)}</text>')
    t(x0 + 5, PY + 84, [("Its table: divorced → female in", 400, INK2)], 12.5)
    t(x0 + 5, PY + 90, [(pct(ex["B"]), 700, OR), (" of rows (real rows: ", 400, INK2), (pct(ex["real"]), 700, INK), (").", 400, INK2)], 12.5)

    # panel 1: targets
    x1, w1 = 104, 102
    panel(x1, w1, "STEP 1", "Target strengths", True)
    t(x1 + 5, PY + 25.5, [("Mined from the 1,000 training rows", 400, INK2)])
    t(x1 + 5, PY + 31, [("(FP-growth [6], then a Fisher test).", 400, INK2)])
    hy = PY + 40
    t(x1 + 5, hy, [("relationship", 600, INK2)], 12)
    t(x1 + 73, hy, [("target", 600, INK2)], 12, "end")
    t(x1 + 97, hy, [("ReTabSyn", 600, OR)], 12, "end")
    s.line(x1 + 5, hy + 2.2, x1 + 97, hy + 2.2, INK, 0.3)
    for k, (lab, rule) in enumerate(EX_RULES):
        yy = hy + 9 + k * 7.6
        t(x1 + 5, yy, [(lab, 400, INK)], 13)
        t(x1 + 73, yy, [(f"{rule['train']:.3f}", 600, INK)], 13, "end")
        t(x1 + 97, yy, [(f"{rule['B']:.3f}", 600, OR)], 13, "end")
    s.line(x1 + 5, hy + 26.6, x1 + 97, hy + 26.6, INK, 0.3)
    t(x1 + 5, PY + 84, [(f"{N_KEEP} per run train the stage; all", 400, INK2)])
    t(x1 + 5, PY + 90, [(f"{F['M']} per run are scored.", 400, INK2)])

    # panel 2: raking
    x2, w2 = 214, 102
    panel(x2, w2, "STEP 2", "Re-weighting (raking [5])", True)
    s.add(f'<text x="{x2 + 5:.2f}" y="{PY + 25.5:.2f}" font-family="\'{SANS}\'" font-size="{12.5 * PT:.3f}" fill="{INK2}">'
          f'Weights <tspan font-family="\'STIX Two Math\'" font-style="italic">w</tspan><tspan font-size="{12.5 * PT * 0.68:.3f}" '
          f'dy="{12.5 * PT * 0.22:.3f}">i</tspan><tspan dy="{-12.5 * PT * 0.22:.3f}"> on {N_POOL:,} rows sampled from</tspan></text>')
    t(x2 + 5, PY + 31, [("ReTabSyn, until every target holds (7).", 400, INK2)])
    t(x2 + 5, PY + 40, [(f"divorced rows in the sample ({POOL_DIV_N:,})", 600, INK2)], 12)
    bx2, bw2 = x2 + 22, w2 - 27
    t(x2 + 5, PY + 48.6, [("before", 400, INK)], 12.5, base="central")
    bar(bx2, PY + 44.6, bw2, 8, POOL_DIV_F, OR, OR_T, f"women {pct(POOL_DIV_F)}", f"{pct(1 - POOL_DIV_F)}")
    t(x2 + 5, PY + 59.6, [("after", 400, INK)], 12.5, base="central")
    bar(bx2, PY + 55.6, bw2, 8, RAKED_DIV_F, BL, BL_T, f"women {pct(RAKED_DIV_F, 1)}", f"men {pct(1 - RAKED_DIV_F, 1)}")
    t(x2 + 5, PY + 70.5, [("↑ ", 700, BL), ("weight on divorced men", 400, INK)], 12.5)
    t(x2 + 5, PY + 76.5, [("↓ ", 700, BL), ("weight on divorced women", 400, INK)], 12.5)
    t(x2 + 5, PY + 84, [("Raking only re-weights rows that", 400, INK2)])
    t(x2 + 5, PY + 90, [("ReTabSyn wrote; it adds none.", 400, INK2)])

    # panel 3: soft pairs
    x3, w3 = 324, 116
    panel(x3, w3, "STEP 3", "Soft preference pairs", True)
    t(x3 + 5, PY + 25.5, [("Two sampled rows with the same first", 400, INK2)])
    t(x3 + 5, PY + 31, [("value; the heavier one is preferred.", 400, INK2)])

    def card(y, lab, col, l1, l2):
        s.rect(x3 + 5, y, w3 - 10, 15.5, fill=PANEL, stroke=HAIR, sw=0.25, rx=1.4)
        s.rect(x3 + 5, y, 1.1, 15.5, fill=col)
        s.add(f'<text x="{x3 + 11:.2f}" y="{y + 8.6:.2f}" font-family="\'STIX Two Math\'" font-style="italic" '
              f'font-size="{16 * PT:.3f}" fill="{col}" dominant-baseline="central">y<tspan font-size="{16 * PT * 0.7:.3f}" '
              f'dy="{-16 * PT * 0.32:.3f}">{lab}</tspan></text>')
        t(x3 + 19.5, y + 6.2, l1, 11.5)
        t(x3 + 19.5, y + 11.9, l2, 11.5)

    K = lambda v: (v, 700, INK)
    N = lambda v: (v, 400, INK2)
    card(PY + 36, "+", BL, [N("age is 44, …, marital-status is "), K("Divorced"), N(",")],
         [N(f"occupation is {field(ex_pair['chosen'], 'occupation')}, …, sex is "), K("Male")])
    card(PY + 55, "−", MUTED, [N("age is 44, …, marital-status is "), K("Divorced"), N(",")],
         [N(f"occupation is {field(ex_pair['rejected'], 'occupation')}, …, sex is "), K("Female")])
    s.add(f'<text x="{x3 + w3 / 2:.2f}" y="{PY + 79:.2f}" font-family="\'STIX Two Math\'" font-size="{21 * PT:.3f}" '
          f'fill="{BL}" text-anchor="middle" dominant-baseline="central"><tspan font-style="italic">q</tspan> = '
          f'{ex_pair["pref_prob"]:.2f}</text>')
    t(x3 + w3 / 2, PY + 88.5, [(f"q from the two weights (8); {N_PAIRS:,} pairs per run", 400, INK2)], 12, "middle")

    # panel 4: calibration DPO
    x4, w4 = 448, 110
    panel(x4, w4, "STEP 4", "Calibration DPO", True)
    t(x4 + 5, PY + 25.5, [("DPO with the soft labels, starting from", 400, INK2)])
    t(x4 + 5, PY + 31, [("ReTabSyn and regularised toward it (9).", 400, INK2)])
    t(x4 + 5, PY + 40, [("divorced → female, share of rows", 600, INK2)], 12)
    lab4, bw4 = 30, w4 - 30 - 16
    rows4 = [("real rows", ex["real"], "#30353D"), ("ReTabSyn", ex["B"], OR), ("CalibTabSyn", ex["C"], BL)]
    for k, (lab, v, col) in enumerate(rows4):
        yy = PY + 44.5 + k * 9.6
        t(x4 + 5, yy + 3.6, [(lab, 600 if k == 2 else 400, BL if k == 2 else INK)], 12.5, base="central")
        s.rect(x4 + lab4, yy, bw4 * v, 7.2, fill=col)
        t(x4 + lab4 + bw4 * v + 1.6, yy + 3.6, [(pct(v), 700, col)], 12.5, base="central")
    xr = x4 + lab4 + bw4 * ex["real"]
    s.line(xr, PY + 43, xr, PY + 74.5, INK, 0.3, dash="1.1 0.8")
    s.add(f'<text x="{x4 + 5:.2f}" y="{PY + 83.5:.2f}" font-family="\'{SANS}\'" font-size="{13 * PT:.3f}" fill="{INK}">'
          f'Optimum: {pi("C", 13)}<tspan font-family="\'STIX Two Math\'">∝ </tspan>{pi("B", 13)}'
          f'<tspan font-family="\'STIX Two Math\'">· </tspan><tspan font-family="\'STIX Two Math\'" '
          f'font-style="italic">w</tspan><tspan dx="2.2">(10)</tspan></text>')
    t(x4 + 5, PY + 89.5, [("ReTabSyn re-weighted toward the real strengths.", 400, INK2)], 12)

    arrow(x0 + w0 + 0.8, x1 - 0.6, "g")
    arrow(x1 + w1 + 0.8, x2 - 0.6, "b")
    arrow(x2 + w2 + 0.8, x3 - 0.6, "b")
    arrow(x3 + w3 + 0.8, x4 - 0.6, "b")
    return s.render("Method: ReTabSyn as given, then the four CalibTabSyn steps on one Adult relationship")


# ------------------------------------------------------------------ figure 4: repair per dataset
def fig_repair(w=272):
    lab, numw, row, top = 41, 25, 10.6, 3
    bw = w - lab - numw
    h = top + row * len(SUM) + 11
    s = SVG(w, h)
    X = lambda v: lab + v * bw
    for t in (0, 0.25, 0.5, 0.75, 1.0):
        s.line(X(t), top - 1, X(t), top + row * len(SUM) - 2.5, HAIR, 0.25)
        s.text(X(t), top + row * len(SUM) + 2.6, pct(t), 12.5, color=INK2, anchor="middle")
    for i, sm in enumerate(SUM):
        y = top + i * row
        bh = 7.2
        s.text(lab - 3, y + bh / 2, sm["name"], 16, 600, INK, "end", base="central")
        s.rect(X(0), y, bw, bh, fill=OR_T)
        s.rect(X(0), y, bw * sm["repair"], bh, fill=BL)
        for v in sm["repair_seeds"]:
            s.line(X(v), y - 1.2, X(v), y + bh + 1.2, INK, 0.45)
        s.text(X(1) + 3, y + bh / 2 + 0.3, pct(sm["repair"]), 22, 700, BL, base="central")
    s.text(X(0.5), h - 1.2, "Share of ReTabSyn’s excess error removed by CalibTabSyn", 14.5, color=INK2,
           anchor="middle")
    return s.render("Share of ReTabSyn's excess relationship error removed by CalibTabSyn, per dataset")


# ------------------------------------------------------------------ MathML
def mi(x, normal=False):
    return f'<mi mathvariant="normal">{x}</mi>' if normal else f"<mi>{x}</mi>"


def mo(x, **a):
    at = "".join(f' {k}="{v}"' for k, v in a.items())
    return f"<mo{at}>{x}</mo>"


def mn(x):
    return f"<mn>{x}</mn>"


def mt(x):
    return f"<mtext>{x}</mtext>"


def row(*x):
    return "<mrow>" + "".join(x) + "</mrow>"


def sub(b, s_):
    return f"<msub>{b}{s_}</msub>"


def sup(b, s_):
    return f"<msup>{b}{s_}</msup>"


def subsup(b, s_, p):
    return f"<msubsup>{b}{s_}{p}</msubsup>"


def under(b, s_):
    return f"<munder>{b}{s_}</munder>"


def frac(a, b):
    return f"<mfrac>{a}{b}</mfrac>"


def sp(w="0.28em"):
    return f'<mspace width="{w}"/>'


def M(*x):
    return "<math>" + "".join(x) + "</math>"


def MB(*x):
    return '<math display="block">' + "".join(x) + "</math>"


LOG, MAX, MIN = row(mi("log"), sp("0.17em")), mi("max"), mi("min")
PI, SIG, BETA, LAMB = mi("π"), mi("σ"), mi("β"), mi("λ")
MINUS, PLUS, EQ = mo("−"), mo("+"), mo("=")
NEG = mo("−", form="prefix")
LP, RP = mo("(", lspace="0", rspace="0", stretchy="false"), mo(")", lspace="0", rspace="0", stretchy="false")
BAR = mo("|", lspace="0", rspace="0", stretchy="false")
YP, YM = sup(mi("y"), mo("+")), sup(mi("y"), mo("−"))
PIREF = sub(PI, mi("ref"))
PI_B, PI_C, PI_A = sub(PI, mi("B", True)), sub(PI, mi("C", True)), sub(PI, mi("A", True))


def call(*args):
    return row(LP, *args, RP)


LB, RB = mo("[", lspace="0", rspace="0", stretchy="false"), mo("]", lspace="0", rspace="0", stretchy="false")
SL = mo("/", lspace="0.1em", rspace="0.1em")
M_INLINE = row(mi("m"), EQ, LOG, LB, PI, call(YP), SL, PIREF, call(YP), RB, MINUS, LOG, LB, PI, call(YM), SL, PIREF, call(YM), RB)


def eq(math, n):
    no = f"({n})" if n != "" else ""
    return f'<div class="eq">{MB(math)}<span class="no">{no}</span></div>'


E1 = row(mi("s"), call(row(mi("A"), mo("→"), mi("b"))), EQ,
         frac(row(mt("rows with "), mi("A"), mt(" and "), mi("b")), row(mt("rows with "), mi("A"))))
E2 = row(sub(mi("L"), mt("GReaT")), EQ, NEG, under(mo("∑"), mi("t")), LOG, PI,
         row(LP, sub(mi("s"), mi("t")), mo("|", stretchy="false"), sub(mi("s"), row(mo("&lt;", lspace="0", rspace="0"), mi("t"))), RP))
E3 = row(under(MAX, PI), sp(), sub(mi("\U0001D53C"), row(mi("x"), mo("∼"), PI)), mo("[", lspace="0", rspace="0", stretchy="false"), mi("R"), call(mi("x")),
         mo("]", lspace="0", rspace="0", stretchy="false"), MINUS, BETA, sp("0.12em"), mi("KL"), row(LP, PI, mo("‖", stretchy="false"), PIREF, RP), sp("0.6em"), mo("⇒"),
         sp("0.6em"), sup(PI, mo("*")), call(mi("x")), mo("∝"), PIREF, call(mi("x")), sp("0.15em"),
         sup(mi("e"), row(mi("R"), call(mi("x")), mo("/"), BETA)))
M_DEF = row(mi("m"), EQ, LOG, frac(row(PI, call(YP)), row(PIREF, call(YP))), MINUS,
            LOG, frac(row(PI, call(YM)), row(PIREF, call(YM))))
E4 = row(sub(mi("L"), mt("ReTabSyn")), EQ, NEG, LOG, SIG, call(BETA, mi("m")), PLUS, LAMB, sp("0.1em"),
         MAX, row(LP, mn("0"), mo(","), sp(), LOG, PIREF, call(YP), MINUS, LOG, PI, call(YP), RP))
E5 = row(mi("E"), EQ, frac(row(under(mo("∑"), mi("k")), sub(mi("p"), mi("k")), sp("0.1em"), BAR,
                               sub(mi("ŝ"), mi("k")), MINUS, sub(mi("s"), mi("k")), BAR),
                           row(under(mo("∑"), mi("k")), sub(mi("p"), mi("k")))))
E6 = row(sub(mi("L"), mi("q")), call(mi("m")), EQ, NEG, mi("q"), sp("0.1em"), LOG, SIG, call(BETA, mi("m")), MINUS,
         call(mn("1"), MINUS, mi("q")), LOG, SIG, call(NEG, BETA, mi("m")), sp("1em"), mo("⇒"), sp("1em"),
         SIG, call(BETA, sup(mi("m"), mo("*"))), EQ, mi("q"))
E7 = row(frac(row(under(mo("∑"), row(mi("i"), mo(":"), sub(mi("A"), mi("k")), mo(","), sub(mi("b"), mi("k")))),
                  sub(mi("w"), mi("i"))),
              row(under(mo("∑"), row(mi("i"), mo(":"), sub(mi("A"), mi("k")))), sub(mi("w"), mi("i")))),
         EQ, sub(mi("t"), mi("k")), mo(","), sp("0.8em"), mi("k"), EQ, mn("1"), mo(","), mo("…"), mo(","), mn(str(N_KEEP)))
E8 = row(sub(mi("q"), row(mi("i"), mi("j"))), EQ, SIG, row(LP, MIN, row(LP, BAR, LOG,
         sub(mi("w"), mi("i")), MINUS, LOG, sub(mi("w"), mi("j")), BAR, mo(","), sp(), mn(f"{CAP:g}"), RP), RP))
E9 = row(sub(mi("L"), mt("CalibTabSyn")), EQ, sub(mi("L"), mi("q")), call(mi("m")), PLUS, LAMB, sp("0.1em"), MAX,
         row(LP, mn("0"), mo(","), sp(), LOG, PI_B, call(YP), MINUS, LOG, PI, call(YP), RP))
E10 = row(sup(mi("m"), mo("*")), EQ, LOG, sup(mi("w"), mo("+")), MINUS, LOG, sup(mi("w"), mo("−")), sp("1em"),
          mo("⇒"), sp("1em"), PI_C, call(mi("x")), mo("∝"), PI_B, call(mi("x")), sp("0.12em"), mi("w"), call(mi("x")))

# ------------------------------------------------------------------ table 1
def results_table():
    head = ("Dataset", "Error E", "“Always”", "Exceptions kept", "AUROC", "Malformed rows")
    out = ['<table class="bk"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"]
    for sm in SUM:
        cell = lambda b, c, f: f'{f(b)} → <b class="c">{f(c)}</b>'
        out.append(
            f"<tr><td>{sm['name']}</td>"
            f"<td>{cell(sm['E_B'], sm['E_C'], num)}</td>"
            f"<td>{cell(sm['hardening_B'], sm['hardening_C'], pct)}</td>"
            f"<td>{cell(sm['exceptions_B'], sm['exceptions_C'], pct)}</td>"
            f"<td>{cell(sm['auroc_B'], sm['auroc_C'], lambda v: num(v))}</td>"
            f"<td>{cell(sm['malformed_B'], sm['malformed_C'], lambda v: pct(v, 1))}</td></tr>")
    out.append("</tbody></table>")
    return "".join(out)


# ------------------------------------------------------------------ page
i = M  # inline maths
REFS = [
    "V. Borisov et al. Language models are realistic tabular data generators. <i>ICLR</i> 2023.",
    "X. Lin et al. ReTabSyn: Realistic tabular data synthesis via reinforcement learning. <i>ICML</i> 2026.",
    "R. Rafailov et al. Direct preference optimization: Your language model is secretly a reward model. <i>NeurIPS</i> 2023.",
    "A. Pal et al. Smaug: Fixing failure modes of preference optimisation with DPO-Positive. <i>arXiv:2402.13228</i>, 2024.",
    "W. E. Deming, F. F. Stephan. On a least squares adjustment of a sampled frequency table when the expected marginal totals are known. <i>Ann. Math. Statist.</i> 11(4), 1940.",
    "J. Han, J. Pei, Y. Yin. Mining frequent patterns without candidate generation. <i>SIGMOD</i> 2000.",
    "N. V. Chawla et al. SMOTE: Synthetic minority over-sampling technique. <i>JAIR</i> 16, 2002.",
    "F. Ding et al. Retiring Adult: New datasets for fair machine learning. <i>NeurIPS</i> 2021.",
]

S1 = f"""
<section id="s1"><h2><span class="n">1</span>Background and motivation</h2>
<p class="lead">A synthetic table is useful only if its columns relate as strongly as the real ones do.</p>
<p>Synthetic tables replace real ones when records cannot be shared. Generators such as GReaT [1] and
ReTabSyn [2] are judged on classifier utility, column shapes, correlations and privacy, but not on how strong each
relationship is.</p>
<p>A relationship {i(mi("A"), mo("→"), mi("b"))} links a condition {i(mi("A"))} on one or two columns to a value
{i(mi("b"))} of another column. Its <b>strength</b> is</p>
{eq(E1, 1)}
<figure>{fig_example()}<figcaption><b>Figure 1.</b> ReTabSyn keeps the direction of this relationship but removes
{pct(exc_removed)} of its exceptions, the divorced men. Real rows: the sealed test split; dashed line: the real share.</figcaption></figure>
<div class="goal"><b>Problem.</b> Given a real table and {i(mi("M"))} relationships in it, generate a synthetic table
that keeps every relationship's real strength, without losing ReTabSyn's classifier utility.</div>
</section>"""

S2 = f"""
<section id="s2"><h2><span class="n">2</span>Prior work: ReTabSyn</h2>
<p class="lead">ReTabSyn [2] fine-tunes GReaT [1] with DPO [3], a form of RL, to raise classifier utility.</p>
<p>GReaT trains GPT-2 on rows written as text (<span class="code">age is 39, sex is Male, &hellip;</span>):</p>
{eq(E2, 2)}
<p>RL fine-tuning maximises a reward {i(mi("R"))} while staying near a reference model; the optimum re-weights the
reference by the reward:</p>
{eq(E3, 3)}
<p>DPO reaches {i(sup(PI, mo("*")))} from preference pairs {i(YP, mo("≻"), YM)} without a reward model.
ReTabSyn adds a DPO-Positive term [4]:</p>
{eq(E4, 4)}
<p class="small">{i(M_INLINE)}; {i(PIREF, EQ, mt("GReaT"))}, {i(BETA, EQ, LAMB, EQ, mn("0.1"))}. The preferred row
{i(YP)} is a real row; {i(YM)} is the same row with its label replaced (Type I) or one correlated column changed
(Type II).</p>
<div class="goal"><b>The gap.</b> ReTabSyn reports AUROC, column shapes, correlation similarity, privacy, and 0.00% violations
of three hard rules on Adult. None of these checks a soft relationship, which should hold in 60% of rows, not 100%.</div>
</section>"""

S3 = f"""
<section id="s3" class="full"><h2><span class="n">3</span>The damage: ReTabSyn turns &ldquo;usually&rdquo; into &ldquo;always&rdquo;</h2>
<div class="split3">
<div class="s3text">
<p class="lead">On every dataset, ReTabSyn's RL stage makes relationships stronger than they really are.</p>
<p>In ReTabSyn's own setting (1,000 real + 5,000 SMOTE rows [7], three seeds, {F['M']} relationships per seed),
each table is scored on sealed real test rows:</p>
{eq(E5, 5)}
<p class="small">{i(sub(mi("s"), mi("k")))}: real strength; {i(sub(mi("ŝ"), mi("k")))}: strength in the table;
{i(sub(mi("p"), mi("k")))}: share of test rows with {i(sub(mi("A"), mi("k")))}. Floor: {i(mi("E"))} of the real training
rows. Soft: real strength 0.70&ndash;0.97.</p>
<ul>
<li>Error {F['ratio']}&times; the floor ({F['ratio_run']}&times; per run).</li>
<li>{F['hard_B']} of soft relationships become &ldquo;always&rdquo; (real rows: 0%).</li>
<li>{F['exc_B']} of real exceptions survive (real rows: {F['exc_F']}).</li>
<li>AUROC change from RL: {F['dauc_rl']}.</li>
</ul>
</div>
<figure class="s3fig">
<div class="legend"><span><i class="k dot"></i>ReTabSyn, one dot per relationship (3 seeds)</span>
<span><i class="k line-o"></i>ReTabSyn, mean per bin</span><span><i class="k line-d"></i>real training rows, mean per bin</span>
<span><i class="k line-g"></i>faithful</span></div>
{fig_damage()}
<figcaption><b>Figure 2.</b> Each relationship's real strength against its strength in ReTabSyn's table. Points above the
diagonal are too strong; the shaded strip is &ldquo;always&rdquo;. Big number: ReTabSyn's error {i(mi("E"))} over the real
rows' error.</figcaption>
</figure>
</div>
</section>"""

S4 = f"""
<section id="s4" class="full"><h2><span class="n">4</span>Architecture: one calibration stage after ReTabSyn</h2>
<figure>{fig_arch()}
<figcaption><b>Figure 3.</b> CalibTabSyn followed on one Adult relationship (seed 0). ReTabSyn runs as released; our
stage (blue) uses only the training rows, ReTabSyn's own samples and ReTabSyn itself. Every table is then scored on the
sealed test split, which no stage reads. (n): equation. &dagger;We restore one separator the released code drops; without
it {pct(sep_before)} of ReTabSyn's rows on Adult cannot be parsed ({pct(sep_after)} with it).</figcaption></figure>
</section>"""

S5 = f"""
<section id="s5"><h2><span class="n">5</span>Our solution: calibrated preferences</h2>
<p class="lead">A hard preference has no stopping point; a soft one stops at the real strength.</p>
<p><b>Why ReTabSyn overshoots.</b> Its label is hard ({i(mi("q"), EQ, mn("1"))}): {i(NEG, LOG, SIG, call(BETA, mi("m")))}
falls for ever as {i(mi("m"))} grows. A soft label {i(mi("q"))} stops:</p>
{eq(E6, 6)}
<p><b>Step 2, re-weighting [5].</b> Weight ReTabSyn's {N_POOL:,} sampled rows so that {N_KEEP} relationships hit their
training-row strengths {i(sub(mi("t"), mi("k")))} from Step 1:</p>
{eq(E7, 7)}
<p><b>Step 3, soft pairs.</b> Two sampled rows with the same first value; the heavier one is {i(YP)}:</p>
{eq(E8, 8)}
<p><b>Step 4, calibration DPO</b> from ReTabSyn, frozen as reference ({i(BETA, EQ, mn(f"{BETA_C:g}"))},
{i(LAMB, EQ, mn(f"{LAM_C:g}"))}; {i(mi("q"), EQ, mn("1"))} gives (4)):</p>
{eq(E9, 9)}
<div class="goal"><b>Where it lands.</b> At the optimum each pair's log-odds move by its log-weight difference,
{eq(E10, 10)}
which is (3) with {i(mi("R"), EQ, LOG, mi("w"))}: ReTabSyn re-weighted to the real strengths. (Adult: after
<span class="code">{ex_pair['prompt']}</span> a divorced man beats a divorced woman, {i(mi("q"), EQ, mn(f"{ex_pair['pref_prob']:.2f}"))}.)</div>
</section>"""

S6 = f"""
<section id="s6"><h2><span class="n">6</span>Results: recovery on every dataset</h2>
<p class="lead">CalibTabSyn lowers the error in {F['c_below']} of {F['runs']} runs and removes {F['repair']} of
ReTabSyn's excess error (mean {F['repair_mean']}).</p>
<figure>{fig_repair()}
<figcaption><b>Figure 4.</b> Repair = {i(call(sub(mi("E"), mt("ReTabSyn")), MINUS, sub(mi("E"), mt("ours"))), mo("/"),
call(sub(mi("E"), mt("ReTabSyn")), MINUS, sub(mi("E"), mt("real"))))}, per seed. Blue: repaired; light: left;
ticks: the three seeds.</figcaption></figure>
<p class="tcap"><b>Table 1.</b> ReTabSyn &rarr; <span class="cb">CalibTabSyn</span>, mean of three seeds. Malformed rows
fall in {F['bad_down']} of {F['runs']} runs.</p>
{results_table()}
<p class="after">Mean AUROC stays within {F['auc_c']} of ReTabSyn's. Relationships held out from the stage gain
less ({F['held']}).</p>
</section>"""

REF_HTML = "".join(f"<li><span>[{k}]</span> {r}</li>" for k, r in enumerate(REFS, 1))

PAGE = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>CalibTabSyn A1 poster</title>
<link rel="stylesheet" href="poster.css">
</head><body>
<div class="sheet">
<div class="topband"></div>
<header>
  <img class="logo" src="assets/iith_logo_full.png" alt="Indian Institute of Technology Hyderabad">
  <div class="titles">
    <h1>CalibTabSyn: Repairing the Relationships that RL Fine-Tuning Breaks in Synthetic Tables</h1>
    <p class="sub">ReTabSyn's RL stage gives a table's relationships {F['ratio']}&times; the error of the real rows.
    A calibrated preference stage removes {F['repair']} of that excess and keeps classifier utility.</p>
    <p class="who"><b>Atharva Lohare</b> (ES23BTECH11010)<span class="sep"></span>Supervisor: <b>Prof. Manish Singh</b></p>
    <p class="dept">Department of Computer Science and Engineering, Indian Institute of Technology Hyderabad</p>
  </div>
</header>
<main>
  <div class="two">{S1}{S2}</div>
  {S3}
  {S4}
  <div class="two">{S5}{S6}</div>
</main>
<footer>
  <div class="fhead"><h3>References</h3><p class="data">Data: UCI Adult, UCI Bank Marketing, UCI Census-Income (KDD),
  ACS Income 2018 [8]. Every number is a mean of three seeds in ReTabSyn's setting.</p></div>
  <ol class="refs">{REF_HTML}</ol>
</footer>
</div>
<script>
/* On screen, scale the whole A1 sheet to fit the window so it reads as a portrait page.
   Printing (and render.py, which opens the page with #raw) uses the sheet at full size. */
(function () {{
  if (location.hash === "#raw") return;
  var root = document.documentElement, W = 594 * 96 / 25.4, H = 841 * 96 / 25.4;
  root.classList.add("fit");
  function fit() {{ root.style.setProperty("--z", Math.min((innerWidth - 40) / W, (innerHeight - 40) / H)); }}
  fit(); addEventListener("resize", fit);
}})();
</script>
</body></html>"""

(HERE / "poster.html").write_text(PAGE)
print("poster.html written;", {k: F[k] for k in ("ratio", "repair", "repair_mean", "M", "held", "auc_c")})
