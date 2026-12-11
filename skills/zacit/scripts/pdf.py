#!/usr/bin/env python3
"""HTML → A4 PDF tím, co je v prostředí k dispozici. Sdílí ho všechny dovednosti.

    python3 pdf.py vstup.html vystup.pdf
    python3 pdf.py --dostupne              # jen vypíše, čím jde PDF udělat

Zkouší postupně Playwright s Chromiem, Chrome nebo Chromium v systému a WeasyPrint, takže
funguje na počítači i v cloudovém kontejneru aplikace Claude. Když nefunguje nic, skončí
kódem 2 a dovednost předá HTML. CSS a fotky musí ležet vedle HTML (relativní cesty).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

PROHLIZECE = ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome", "msedge")
PEVNE_CESTY = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
)


def prohlizec() -> str | None:
    for jmeno in PROHLIZECE:
        cesta = shutil.which(jmeno)
        if cesta:
            return cesta
    return next((c for c in PEVNE_CESTY if Path(c).exists()), None)


def chromium_playwright() -> bool:
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            return Path(p.chromium.executable_path).exists()
    except Exception:  # noqa: BLE001 – modul chybí nebo prohlížeč není stažený
        return False


def weasyprint_jde() -> bool:
    try:
        import weasyprint  # noqa: F401
    except Exception:  # noqa: BLE001 – bez systémových knihoven (pango) import padá
        return False
    return True


def _playwright(src: Path, out: Path) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(src.as_uri(), wait_until="networkidle")
            page.emulate_media(media="print")
            page.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        finally:
            browser.close()


def _prohlizec(src: Path, out: Path) -> None:
    cesta = prohlizec()
    if not cesta:
        raise FileNotFoundError("Chrome ani Chromium v systému nejsou")
    prikaz = [cesta, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
              "--print-to-pdf-no-header", f"--print-to-pdf={out}", src.as_uri()]
    subprocess.run(prikaz, capture_output=True, timeout=180, check=True)
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError("prohlížeč nevytvořil PDF")


def _weasyprint(src: Path, out: Path) -> None:
    from weasyprint import HTML

    HTML(filename=str(src)).write_pdf(str(out))


ZPUSOBY = (("playwright", _playwright), ("prohlizec", _prohlizec), ("weasyprint", _weasyprint))


def dostupne() -> list[str]:
    """Způsoby, které v tomto prostředí nejspíš projdou (bez zkušebního tisku)."""
    zjisti = {"playwright": chromium_playwright, "prohlizec": lambda: prohlizec() is not None,
              "weasyprint": weasyprint_jde}
    return [jmeno for jmeno, _ in ZPUSOBY if zjisti[jmeno]()]


def html_na_pdf(html: str | Path, pdf: str | Path) -> str:
    """Vytvoří PDF a vrátí, čím. Když neprojde žádný způsob, vyhodí RuntimeError s důvody."""
    src, out = Path(html).resolve(), Path(pdf).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Nenalezeno: {src}")
    out.parent.mkdir(parents=True, exist_ok=True)
    chyby = []
    for jmeno, zpusob in ZPUSOBY:
        try:
            zpusob(src, out)
            return jmeno
        except Exception as e:  # noqa: BLE001 – zkus další způsob
            chyby.append(f"{jmeno}: {str(e).strip().splitlines()[0] if str(e).strip() else type(e).__name__}")
    raise RuntimeError("PDF nejde vytvořit (" + "; ".join(chyby) + "). Předej HTML.")


def main(argv: list[str]) -> int:
    if argv == ["--dostupne"]:
        print(json.dumps({"dostupne": dostupne()}, ensure_ascii=False))
        return 0
    if len(argv) != 2:
        print("Použití: pdf.py <vstup.html> <vystup.pdf> | pdf.py --dostupne", file=sys.stderr)
        return 1
    try:
        zpusob = html_na_pdf(argv[0], argv[1])
    except (RuntimeError, FileNotFoundError) as e:
        print(e, file=sys.stderr)
        return 2
    print(f"Hotovo ({zpusob}): {Path(argv[1]).resolve()}")
    return 0


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
