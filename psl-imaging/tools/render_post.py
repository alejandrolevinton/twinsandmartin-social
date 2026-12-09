#!/usr/bin/env python3
"""Render PSL Imaging post artboards (.dc.html from the Claude design canvas) to 1080x1350 JPEGs.

Usage:
  python3 -I render_post.py ARTBOARD.dc.html=OUTPUT.jpg [ARTBOARD.dc.html=OUTPUT.jpg ...]

- /_blob/<id> picture links are mapped to local files with blobs.json (next to this script).
  Add a line there for any new picture uploaded to the canvas, and put the file in ../assets/.
- Fonts come from ../assets/fonts (Montserrat, Open Sans), so no internet is needed.
- Prints each output's size and scrollHeight; scrollHeight must be 1350 (nothing overflowing).
"""
import io, json, os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
W, H = 1080, 1350

FONT_CSS = """
@font-face { font-family: 'Montserrat'; src: url('%s') format('truetype'); font-weight: 100 900; }
@font-face { font-family: 'Open Sans'; src: url('%s') format('truetype'); font-weight: 300 800; }
""" % ((ASSETS / "fonts" / "Montserrat.ttf").as_uri(), (ASSETS / "fonts" / "OpenSans.ttf").as_uri())


def to_plain_html(src: str, blobs: dict) -> str:
    h = src.replace('<script src="./support.js"></script>', "")
    h = re.sub(r'<script type="text/x-dc".*?</script>', "", h, flags=re.S)
    h = re.sub(r"<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>", "", h)
    for t in ("<x-dc>", "</x-dc>", "<helmet>", "</helmet>"):
        h = h.replace(t, "")
    for blob, rel in blobs.items():
        h = h.replace(blob, (HERE / rel).resolve().as_uri())
    left = re.findall(r"/_blob/[0-9a-f]+", h)
    if left:
        sys.exit(f"no local file for {sorted(set(left))}: add them to blobs.json and ../assets/")
    return h.replace("</head>", f"<style>{FONT_CSS}</style></head>", 1)


def launch(pw):
    try:
        return pw.chromium.launch(args=["--allow-file-access-from-files"])
    except Exception:
        for exe in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
            if os.path.exists(exe):
                return pw.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"])
        raise


def main():
    pairs = [a.split("=", 1) for a in sys.argv[1:]]
    if not pairs or any(len(p) != 2 for p in pairs):
        sys.exit(__doc__)
    blobs = json.loads((HERE / "blobs.json").read_text())
    tmp = HERE / ".render-tmp"
    tmp.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b = launch(pw)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for src, out in pairs:
            page_file = tmp / (Path(src).stem + ".html")
            page_file.write_text(to_plain_html(Path(src).read_text(), blobs))
            pg.goto(page_file.as_uri())
            pg.wait_for_load_state("load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            sh = pg.evaluate("document.documentElement.scrollHeight")
            png = pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Image.open(io.BytesIO(png)).convert("RGB").save(out, "JPEG", quality=94, subsampling=0, optimize=True)
            print(f"{out}: {W}x{H} scrollHeight={sh}" + ("" if sh <= H else "  <-- OVERFLOW"))
        b.close()
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()


if __name__ == "__main__":
    main()
