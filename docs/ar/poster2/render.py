"""Print poster.html to poster.pdf (A1, vector) and poster.png (preview) with headless Chromium,
and report any block that overflows the sheet.

Needs Playwright + Chromium, which are not in the retabsyn_ar env. They live in the deck session's
scratchpad (set PW_ROOT to move them):
  $PW_ROOT/pwenv/bin/python      Python 3.11 with playwright 1.64.1
  $PW_ROOT/pwbrowsers            Chromium headless shell 1248 (Chrome 156)
  $PW_ROOT/libenv/lib            shared libraries Chromium needs on this cluster
Run:  bash docs/ar/poster2/render.sh   (sets those paths and calls this file)
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
import re


def open_whole_page(path):
    """Append an incremental update so viewers open the portrait sheet as one whole page
    (/OpenAction [page /Fit], /PageLayout /SinglePage). Chromium's own bytes are left untouched."""
    import hashlib, os
    d = path.read_bytes()
    cat_no, cat_body = re.search(rb"(\d+) 0 obj\s*<<(/Type /Catalog.*?)>>\s*endobj", d, re.S).groups()
    page = re.search(rb"/Kids \[(\d+) 0 R", d).group(1)
    page_body = re.search(rb"\n" + page + rb" 0 obj\s*<<(/Type /Page\b.*?)>>\s*endobj", d, re.S).group(1)
    media = re.search(rb"/MediaBox\s*(\[[^\]]+\])", page_body).group(1)
    w, h = (float(v) for v in media.strip(b"[]").split()[2:4])
    assert h > w, "page is not portrait"
    size = re.search(rb"trailer\s*<<.*?/Size (\d+)", d, re.S).group(1)
    info = re.search(rb"trailer\s*<<.*?/Info (\d+ 0 R)", d, re.S).group(1)
    prev = re.findall(rb"startxref\s*(\d+)", d)[-1]
    uid = hashlib.md5(d + os.urandom(16)).hexdigest().upper().encode()     # new ID: viewers forget old view state
    objs = [(cat_no, cat_body + b"\n/OpenAction [" + page + b" 0 R /Fit]\n/PageLayout /SinglePage\n/PageMode /UseNone"),
            (page, page_body + b"\n/CropBox " + media + b"\n/Rotate 0")]
    out, entries = d, []
    for no, body in objs:
        entries.append((int(no), len(out) + 1))
        out += b"\n" + no + b" 0 obj\n<<" + body + b">>\nendobj\n"
    xref = len(out)
    table = b"".join(f"{no} 1\n{off:010d} 00000 n \n".encode() for no, off in sorted(entries))
    out += (b"xref\n" + table + b"trailer\n<</Size " + size + b"\n/Root " + cat_no + b" 0 R\n/Info " + info +
            b"\n/ID [<" + uid + b"> <" + uid + b">]\n/Prev " + prev + b">>\nstartxref\n" + str(xref).encode() + b"\n%%EOF\n")
    path.write_bytes(out)

HERE = Path(__file__).resolve().parent
scale = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
MM = 96 / 25.4

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": round(594 * MM), "height": round(841 * MM)}, device_scale_factor=scale)
    pg.goto((HERE / "poster.html").as_uri() + "#raw")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(600)
    info = pg.evaluate("""() => {
      const mm = 25.4 / 96, r = e => e.getBoundingClientRect();
      const main = document.querySelector('main'), foot = document.querySelector('footer');
      const out = {sheet_overflow_mm: (document.querySelector('.sheet').scrollHeight - document.querySelector('.sheet').clientHeight) * mm,
                   main_overflow_mm: (main.scrollHeight - main.clientHeight) * mm,
                   footer_top_mm: r(foot).top * mm, footer_bottom_mm: r(foot).bottom * mm, sections: {}};
      for (const s of document.querySelectorAll('section')) {
        const kids = [...s.querySelectorAll(':scope > *, :scope > div > *')];
        const content = Math.max(...kids.map(k => r(k).bottom)) - r(s).top;
        out.sections[s.id] = [Math.round(r(s).top * mm), Math.round(r(s).bottom * mm), Math.round(content * mm)];
      }
      out.fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight + ' ' + f.style);
      out.wide = [...document.querySelectorAll('.eq math, figure svg, table')].filter(e => e.getBoundingClientRect().width > e.parentElement.getBoundingClientRect().width + 1).map(e => e.closest('section').id + ':' + e.tagName);
      return out; }""")
    pg.pdf(path=str(HERE / "poster.pdf"), width="594mm", height="841mm", print_background=True, prefer_css_page_size=True)
    open_whole_page(HERE / "poster.pdf")
    pg.screenshot(path=str(HERE / ("poster.png" if scale == 1 else f"poster_x{scale:g}.png")), full_page=False)
    b.close()
print(json.dumps(info, indent=1))
