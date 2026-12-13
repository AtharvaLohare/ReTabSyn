"""Print docs/ar/poster/poster.html to A1 PDFs with headless Chromium (Playwright).

Writes poster.pdf (A1 portrait) and preview.png.
Run with the separate tools environment, not retabsyn_ar:
    ~/tools/pwvenv/bin/python docs/ar/poster/render_pdf.py
Chromium's missing system libraries were unpacked (no root) into ~/tools/chromelibs; the shared Anaconda lib
directory supplies the rest. Fonts load from Google Fonts, so the machine needs internet access.
"""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
LIBS = [str(Path.home() / "tools/chromelibs/root/usr/lib/x86_64-linux-gnu"), "/share/apps/anaconda3/2024.02-1/lib"]
ENV = dict(os.environ, LD_LIBRARY_PATH=":".join(LIBS + [os.environ.get("LD_LIBRARY_PATH", "")]))
os.environ["PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS"] = "1"   # the check does not see the libraries above

with sync_playwright() as p:
    browser = p.chromium.launch(env=ENV)
    page = browser.new_page(viewport={"width": 2300, "height": 1400}, device_scale_factor=1)
    page.goto((HERE / "poster.html").as_uri(), wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.emulate_media(media="print")
    page.evaluate("() => { fit(); fitEquations(); }")
    k = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--k')")
    over = page.evaluate("[...document.querySelectorAll('.col')].map(c => c.scrollHeight - c.clientHeight)")
    page.pdf(path=str(HERE / "poster.pdf"), width="594mm", height="841mm", print_background=True,
             prefer_css_page_size=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    page.locator("#sheet").screenshot(path=str(HERE / "preview.png"), scale="css")
    print(f"text scale --k={k.strip()}, column overflow px={over}")
    browser.close()
print("wrote poster.pdf and preview.png")
