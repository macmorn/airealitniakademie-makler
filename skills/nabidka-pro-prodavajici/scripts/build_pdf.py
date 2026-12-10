#!/usr/bin/env python3
"""
Převede hotové HTML ocenění na A4 PDF.

    python3 build_pdf.py oceneni.html oceneni.pdf

report.css i fotky musí ležet vedle HTML (relativní cesty), protože se
stránka načítá přes file:// a Chromium si je dotáhne sám.
"""
import sys
import pathlib

from playwright.sync_api import sync_playwright


def build(html_path: str, pdf_path: str) -> None:
    src = pathlib.Path(html_path).resolve()
    if not src.exists():
        sys.exit(f"Nenalezeno: {src}")

    out = pathlib.Path(pdf_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(src.as_uri(), wait_until="networkidle")
        page.emulate_media(media="print")
        page.pdf(
            path=str(out),
            format="A4",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        browser.close()

    print(f"Hotovo: {out}")


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3:
        sys.exit("Použití: build_pdf.py <vstup.html> <vystup.pdf>")
    build(sys.argv[1], sys.argv[2])
