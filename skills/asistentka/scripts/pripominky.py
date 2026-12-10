#!/usr/bin/env python3
"""Připomínky: co zapadlo a co je potřeba řešit. Lhůty počítá skript, ne odhad.

Použití:
    python3 pripominky.py --vstup vstup.json

Formát vstupu a výstupu: viz skills/asistentka/references/ukoly.md.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import casy  # noqa: E402

VYCHOZI_LIMITY = {
    "makler_neodpovedel_pd": 2,
    "klient_neodpovedel_dni": 5,
    "zakazka_bez_aktivity_dni": 14,
    "zpetna_vazba_dni": 1,
    "shrnuti_vlastnik_dni": 7,
}


def _den(iso: str | None) -> date | None:
    return casy.cas(iso).astimezone(casy.TZ).date() if iso else None


def _zaznam(typ, nalehavost, objekt, navrh, dni=None) -> dict:
    return {
        "typ": typ,
        "nalehavost": nalehavost,
        "objekt_id": objekt["id"],
        "nemovitost_id": objekt.get("nemovitost_id") or (objekt["id"] if typ == "zakazka_stoji" else None),
        "klient_id": objekt.get("klient_id"),
        "dni": dni,
        "navrh": navrh,
    }


def spocitej(vstup: dict) -> list[dict]:
    nyni = casy.cas(vstup["nyni"])
    dnes = nyni.astimezone(casy.TZ).date()
    lim = {**VYCHOZI_LIMITY, **vstup.get("limity", {})}
    out: list[dict] = []
    pristi_pd = dnes + timedelta(days=1)
    while not casy.je_pracovni_den(pristi_pd):
        pristi_pd += timedelta(days=1)

    for v in vstup.get("vlakna", []):
        pri, odc = v.get("posledni_prichozi"), v.get("posledni_odchozi")
        if pri and (not odc or casy.cas(pri) > casy.cas(odc)):
            pd = casy.pracovni_dny_mezi(_den(pri), dnes)
            if pd >= lim["makler_neodpovedel_pd"]:
                out.append(_zaznam("makler_neodpovedel", 1, v, "odpovedet", pd))
        elif odc and v.get("ceka_na_klienta") and (not pri or casy.cas(odc) > casy.cas(pri)):
            dni = (dnes - _den(odc)).days
            if dni >= lim["klient_neodpovedel_dni"]:
                out.append(_zaznam("klient_neodpovedel", 2, v, "koncept_pripominky", dni))

    for u in vstup.get("ukoly", []):
        if u.get("stav") == "hotovo" or not u.get("termin"):
            continue
        termin = date.fromisoformat(u["termin"])
        if termin < dnes:
            out.append(_zaznam("ukol_po_terminu", 1, u, "vyridit", (dnes - termin).days))
        elif termin == dnes:
            out.append(_zaznam("ukol_dnes", 1, u, "vyridit", 0))
        elif termin == pristi_pd:  # příští pracovní den (úkol na pondělí se připomene v pátek)
            out.append(_zaznam("ukol_zitra", 2, u, "pripravit", (termin - dnes).days))

    for n in vstup.get("nemovitosti", []):
        if n.get("faze") == "uzavreno" or not n.get("posledni_aktivita"):
            continue
        dni = (dnes - _den(n["posledni_aktivita"])).days
        if dni >= lim["zakazka_bez_aktivity_dni"]:
            navrh = "podklad_cena" if n.get("faze") == "inzerce" else "zkontrolovat"
            out.append(_zaznam("zakazka_stoji", 3, n, navrh, dni))

    for pr in vstup.get("prohlidky", []):
        if pr.get("stav") == "predbezne" and pr.get("platnost_do") and casy.cas(pr["platnost_do"]) <= nyni:
            out.append(_zaznam("predbezna_vyprsela", 1, pr, "uvolnit"))
        elif pr.get("stav") in ("potvrzeno", "probehlo") and not pr.get("zpetna_vazba") and casy.cas(pr["konec"]) < nyni:
            dni = (dnes - _den(pr["konec"])).days
            if dni >= lim["shrnuti_vlastnik_dni"]:
                out.append(_zaznam("chybi_zpetna_vazba", 2, pr, "shrnuti_vlastnikovi", dni))
            elif dni >= lim["zpetna_vazba_dni"]:
                out.append(_zaznam("chybi_zpetna_vazba", 3, pr, "dotaz_zajemci", dni))

    out.sort(key=lambda r: (r["nalehavost"], r["typ"], r["objekt_id"]))
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--vstup", required=True)
    a = p.parse_args(argv)
    with open(a.vstup, encoding="utf-8") as f:
        print(json.dumps(spocitej(json.load(f)), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
