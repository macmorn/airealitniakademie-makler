#!/usr/bin/env python3
"""První nastavení: zjistí, které knihovny pro PDF a XLSX chybí, a na pokyn je doinstaluje.

Výsledek si zapíše do <kořen>/.priprava.json, aby se plugin neptal znovu.

Použití:
    python3 priprava.py --koren Nemovitosti zkontrolovat     # jen zjistí stav (nic neinstaluje)
    python3 priprava.py --koren Nemovitosti instalovat       # doinstaluje chybějící a zapíše výsledek
    python3 priprava.py --koren Nemovitosti odmitnout        # makléř instalaci nechce: zapíše omezení
    python3 priprava.py --koren Nemovitosti stav             # vypíše uložený výsledek
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ZAZNAM = ".priprava.json"
MIN_PYTHON = (3, 10)

# balíček pip → (modul, k čemu je)
KNIHOVNY = {
    "openpyxl": ("openpyxl", "XLSX investiční analýzy"),
    "weasyprint": ("weasyprint", "PDF investiční analýzy"),
    "playwright": ("playwright", "PDF náborové nabídky"),
}


def dnes() -> str:
    return datetime.now(timezone.utc).astimezone().date().isoformat()


def modul_funguje(modul: str) -> bool:
    if importlib.util.find_spec(modul) is None:
        return False
    try:
        __import__(modul)
    except Exception:  # noqa: BLE001 – např. weasyprint bez systémových knihoven
        return False
    return True


def chromium_je() -> bool:
    if not modul_funguje("playwright"):
        return False
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            return Path(p.chromium.executable_path).exists()
    except Exception:  # noqa: BLE001
        return False


def zkontrolovat() -> dict:
    chybi = [balik for balik, (modul, _) in KNIHOVNY.items() if not modul_funguje(modul)]
    if "playwright" not in chybi and not chromium_je():
        chybi.append("chromium")
    return {
        "python_ok": sys.version_info[:2] >= MIN_PYTHON,
        "python": ".".join(map(str, sys.version_info[:3])),
        "chybi": chybi,
    }


def _pip(baliky: list[str]) -> tuple[bool, str]:
    zakladni = [sys.executable, "-m", "pip", "install", "--quiet", *baliky]
    pokusy = [zakladni, [*zakladni, "--user"], [*zakladni, "--user", "--break-system-packages"]]
    posledni = ""
    for prikaz in pokusy:
        vysledek = subprocess.run(prikaz, capture_output=True, text=True, timeout=600, check=False)
        if vysledek.returncode == 0:
            return True, ""
        posledni = (vysledek.stderr or vysledek.stdout).strip().splitlines()[-1:] or [""]
        posledni = posledni[0]
    return False, posledni


def instalovat(chybi: list[str]) -> dict:
    nainstalovano, selhalo = [], {}
    baliky = [b for b in chybi if b in KNIHOVNY]
    if baliky:
        ok, chyba = _pip(baliky)
        for b in baliky:
            if ok and modul_funguje(KNIHOVNY[b][0]):
                nainstalovano.append(b)
            else:
                selhalo[b] = chyba or "balíček se nainstaloval, ale nejde načíst (chybí systémové knihovny?)"
    if "chromium" in chybi or "playwright" in nainstalovano:
        vysledek = subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            capture_output=True,
            text=True,
            timeout=900,
            check=False,
        )
        if vysledek.returncode == 0 and chromium_je():
            nainstalovano.append("chromium")
        else:
            selhalo["chromium"] = (vysledek.stderr or vysledek.stdout).strip()[-200:] or "neznámá chyba"
    return {"nainstalovano": nainstalovano, "selhalo": selhalo}


def omezeni(chybi: list[str]) -> list[str]:
    co = []
    if "openpyxl" in chybi:
        co.append("investiční analýza bez XLSX")
    if "weasyprint" in chybi:
        co.append("investiční analýza jako HTML místo PDF")
    if "playwright" in chybi or "chromium" in chybi:
        co.append("náborová nabídka jako HTML místo PDF")
    return co


def uloz(koren: Path, data: dict) -> None:
    koren.mkdir(parents=True, exist_ok=True)
    with open(koren / ZAZNAM, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="První nastavení pluginu")
    parser.add_argument("--koren", default="Nemovitosti")
    parser.add_argument("prikaz", choices=["zkontrolovat", "instalovat", "odmitnout", "stav"])
    args = parser.parse_args(argv)
    koren = Path(args.koren)

    if args.prikaz == "stav":
        cesta = koren / ZAZNAM
        print(cesta.read_text(encoding="utf-8") if cesta.exists() else '{"hotovo": false}')
        return 0

    stav = zkontrolovat()
    vysledek = {
        "datum": dnes(),
        "python": stav["python"],
        "python_ok": stav["python_ok"],
        "spoustec": sys.executable,
    }
    if args.prikaz == "instalovat" and stav["chybi"]:
        try:
            vysledek.update(instalovat(stav["chybi"]))
        except (OSError, subprocess.SubprocessError) as e:
            vysledek.update({"nainstalovano": [], "selhalo": {"instalace": str(e)}})
        stav = zkontrolovat()
    vysledek["chybi"] = stav["chybi"]
    vysledek["omezeni"] = omezeni(stav["chybi"])
    vysledek["hotovo"] = args.prikaz in {"instalovat", "odmitnout"} or not stav["chybi"]
    if args.prikaz == "odmitnout":
        vysledek["odmitnuto"] = True
    if vysledek["hotovo"]:
        uloz(koren, vysledek)
    print(json.dumps(vysledek, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main())
