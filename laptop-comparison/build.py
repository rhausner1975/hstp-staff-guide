#!/usr/bin/env python3
"""Build the Vision9 laptop comparison handout: template.html -> laptop-comparison.pdf

Generates QR codes for the Canadian product pages, inlines the webfonts as data
URIs so the render is self-contained, then prints to PDF with headless Chromium.
"""
import base64, io, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent.resolve()
BUILD = HERE / ".build"
CHROME = "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"
FONT_DIR = pathlib.Path.home() / ".fonts"

URLS = {
    "QR_X1": "https://www.lenovo.com/ca/en/p/laptops/thinkpad/thinkpadx1/"
             "lenovo-thinkpad-x1-carbon-gen-14-aura-edition-14-inch-intel/len101t0159",
    "QR_YG": "https://www.lenovo.com/ca/en/p/laptops/yoga/yoga-slim-series/"
             "lenovo-yoga-slim-7i-ultra-gen-11-aura-edition-14-inch-intel/len101y0064",
    "QR_SF": "https://www.microsoft.com/en-ca/store/configure/"
             "surface-laptop-13-8-inch-8th-edition/8mzbmmcjzpmf",
}
QR_DARK = "#0B3D5C"


def qr_svg(url: str) -> str:
    import segno
    buf = io.BytesIO()
    segno.make(url, error="l").save(
        buf, kind="svg", scale=4, border=2,
        dark=QR_DARK, light=None, xmldecl=False, svgns=True, omitsize=True,
    )
    return buf.getvalue().decode("utf-8").strip()


def font_data_uri(name: str) -> str:
    raw = (FONT_DIR / name).read_bytes()
    return "data:font/ttf;base64," + base64.b64encode(raw).decode("ascii")


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    html = (HERE / "template.html").read_text(encoding="utf-8")

    for key, url in URLS.items():
        html = html.replace("{{%s}}" % key, qr_svg(url))
    if "{{" in html:
        print("ERROR: unsubstituted placeholder remains", file=sys.stderr)
        return 1

    for ttf in ("Inter.ttf", "Inter-Italic.ttf", "SourceSerif4.ttf"):
        html = html.replace("file:///root/.fonts/%s" % ttf, font_data_uri(ttf))

    src = BUILD / "handout.html"
    src.write_text(html, encoding="utf-8")

    out = HERE / "laptop-comparison.pdf"
    if out.exists():
        out.unlink()
    cmd = [
        CHROME, "--headless", "--no-sandbox", "--disable-gpu",
        "--disable-dev-shm-usage", "--font-render-hinting=none",
        "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=20000", "--print-to-pdf=%s" % out, src.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out.exists():
        print(res.stdout, res.stderr, file=sys.stderr)
        return 1
    print("built %s  (%.0f KB)" % (out.name, out.stat().st_size / 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
