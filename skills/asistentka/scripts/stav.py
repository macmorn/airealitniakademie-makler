#!/usr/bin/env python3
"""Vykreslí stav.md do složky nemovitosti: fáze, otevřené úkoly, prohlídky, poslední události.

Použití:
    python3 stav.py --vstup stav.json --vystup "Nemovitosti/Novák – Vinohradská 12/stav.md"
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import casy  # noqa: E402

FAZE = {
    "nabor": "Nábor",
    "smlouva": "Podpis smlouvy",
    "priprava": "Příprava",
    "inzerce": "Inzerce a prohlídky",
    "rezervace": "Rezervace",
    "prevod": "Kupní smlouva a převod",
    "uzavreno": "Uzavřeno",
}
STAV_PROHLIDKY = {"navrzeno": "navrženo", "predbezne": "předběžně", "potvrzeno": "potvrzeno"}


def _datum(d: date) -> str:
    return f"{d.day}. {d.month}. {d.year}"


def _cas(iso: str, s_hodinou: bool = True) -> str:
    d = casy.cas(iso).astimezone(casy.TZ)
    return f"{_datum(d.date())} {d:%H:%M}" if s_hodinou else _datum(d.date())


def _kc(castka) -> str:
    return f"{int(round(float(castka))):,}".replace(",", " ") + " Kč"


def vykresli(v: dict) -> str:
    n = v["nemovitost"]
    faze = FAZE.get(n.get("faze"), n.get("faze") or "neznámá")
    if n.get("navrh_faze"):
        faze += f" (navrženo: {FAZE.get(n['navrh_faze'], n['navrh_faze'])})"
    r = [
        f"# Stav zakázky – {n['adresa']}",
        "",
        f"_Přepisuje asistentka při každém běhu, ručně sem nepište. Aktualizováno {_cas(v['aktualizovano'])}._",
        "",
        f"- **Fáze:** {faze}",
    ]
    if n.get("cena"):
        r.append(f"- **Cena:** {_kc(n['cena'])}{' měsíčně' if n.get('druh') == 'pronajem' else ''}")
    r += ["", "## Otevřené úkoly", ""]
    ukoly = [u for u in v.get("ukoly", []) if u.get("stav") != "hotovo"]
    for u in ukoly:
        radek = f"- [ ] {u['nazev']}"
        if u.get("termin"):
            radek += f" (do {_datum(date.fromisoformat(u['termin']))})"
        if u.get("stav") == "pripraveno":
            radek += " – připraveno, zkontrolujte"
        r.append(radek)
    if not ukoly:
        r.append("Žádné otevřené úkoly.")
    r += ["", "## Prohlídky", ""]
    nyni = casy.cas(v["aktualizovano"])
    prohlidky = sorted(
        (p for p in v.get("prohlidky", []) if p.get("stav") in STAV_PROHLIDKY and casy.cas(p["zacatek"]) > nyni),
        key=lambda p: casy.cas(p["zacatek"]),
    )
    for p in prohlidky:
        r.append(f"- {_cas(p['zacatek'])} – {p.get('klient', '')} ({STAV_PROHLIDKY[p['stav']]})")
    if not prohlidky:
        r.append("Žádné naplánované prohlídky.")
    r += ["", "## Poslední události", ""]
    udalosti = sorted(v.get("udalosti", []), key=lambda u: casy.cas(u["datum"]), reverse=True)[:5]
    for u in udalosti:
        r.append(f"- {_cas(u['datum'], s_hodinou=False)} – {u['text']}")
    if not udalosti:
        r.append("Zatím nic.")
    return "\n".join(r) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--vstup", required=True)
    p.add_argument("--vystup", required=True)
    a = p.parse_args(argv)
    with open(a.vstup, encoding="utf-8") as f:
        md = vykresli(json.load(f))
    cil = Path(a.vystup)
    cil.parent.mkdir(parents=True, exist_ok=True)
    cil.write_text(md, encoding="utf-8")
    print(cil)
    return 0


if __name__ == "__main__":
    sys.exit(main())
