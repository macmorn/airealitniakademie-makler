#!/usr/bin/env python3
"""Dojezdy mezi místy: geokódování adres přes RÚIAN (ČÚZK), odhad času, volitelně trasy Mapy.com.

Použití:
    python3 dojezdy.py geokoduj "Vinohradská 12, Praha 2"
    python3 dojezdy.py geokoduj "Vinohradská 12, Praha 2" --odpoved ruian.json   # bez sítě ze skriptu
    python3 dojezdy.py matice --mista mista.json [--prostredek auto|mhd] [--klic-mapy KLIC]

mista.json: {"vychozi": {"lat": 50.07, "lon": 14.43}, "n_vinohradska-12": {...}, ...}
Výstup matice: {"vychozi|n_vinohradska-12": 15, ...} v minutách.
"""

from __future__ import annotations

import argparse
import json
import math
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RUIAN_URL = (
    "https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/Vyhledavaci_sluzba_nad_daty_RUIAN/"
    "MapServer/exts/GeocodeSOE/findAddressCandidates"
)
MAPY_URL = "https://api.mapy.com/v1/routing/route"
SILNICNI_FAKTOR = 1.3  # silnice nevedou vzdušnou čarou
PARKOVANI_MIN = 5
MIN_SKORE = 90


def vzdalenost_km(a: dict, b: dict) -> float:
    r = 6371.0
    f1, f2 = math.radians(a["lat"]), math.radians(b["lat"])
    df, dl = f2 - f1, math.radians(b["lon"] - a["lon"])
    h = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def _na_5(minuty: float) -> int:
    return int(math.ceil(minuty / 5) * 5)


def odhad_minut(a: dict, b: dict, prostredek: str = "auto") -> int:
    """Odhad dojezdu bez mapy: vzdálenost × silniční faktor, rychlost podle délky cesty."""
    km = vzdalenost_km(a, b) * SILNICNI_FAKTOR
    if km < 0.3:
        return 0
    if prostredek == "mhd":
        return _na_5(10 + km / 18 * 60)  # 10 min chůze a čekání, průměr 18 km/h
    rychlost = 20 if km < 3 else 30 if km < 15 else 60
    return _na_5(PARKOVANI_MIN + km / rychlost * 60)


def _ssl_kontext() -> ssl.SSLContext:
    """Ověřovací kontext; python.org Python na macOS často nemá CA, tak doplní systémová."""
    ctx = ssl.create_default_context()
    if ctx.cert_store_stats()["x509_ca"] == 0 and Path("/etc/ssl/cert.pem").exists():
        ctx.load_verify_locations("/etc/ssl/cert.pem")
    return ctx


def _stahni_json(url: str) -> dict:
    pozadavek = urllib.request.Request(url, headers={"User-Agent": "airealitniakademie-asistentka"})
    with urllib.request.urlopen(pozadavek, timeout=15, context=_ssl_kontext()) as odpoved:
        return json.load(odpoved)


def url_dotazu(adresa: str) -> str:
    return f"{RUIAN_URL}?" + urllib.parse.urlencode({"SingleLine": adresa, "outSR": 4326, "f": "json"})


def geokoduj(adresa: str, data: dict | None = None) -> dict | None:
    """`data` = odpověď RÚIAN stažená jinak (cloudový kontejner bez přístupu k ČÚZK)."""
    if data is None:
        data = _stahni_json(url_dotazu(adresa))
    kandidati = [c for c in data.get("candidates", []) if c.get("score", 0) >= MIN_SKORE]
    if not kandidati:
        return None
    nejlepsi = max(k["score"] for k in kandidati)
    top = [k for k in kandidati if k["score"] == nejlepsi]
    if len({k["address"] for k in top}) > 1:
        return None  # více různých adres se stejným skóre → nejednoznačné
    c = top[0]
    return {"lat": c["location"]["y"], "lon": c["location"]["x"], "adresa_ruian": c["address"]}


def trasa_mapy(a: dict, b: dict, klic: str) -> int:
    dotaz = urllib.parse.urlencode(
        {"start": f'{a["lon"]},{a["lat"]}', "end": f'{b["lon"]},{b["lat"]}', "routeType": "car_fast", "apikey": klic}
    )
    return _na_5(_stahni_json(f"{MAPY_URL}?{dotaz}")["duration"] / 60)


def matice(mista: dict, prostredek: str = "auto", klic: str | None = None, info: dict | None = None) -> dict:
    """Matice dojezdů v minutách. Po první chybě Mapy.com už API nevolá; `info["mapy_nedostupne"]` to ohlásí."""
    vysledek = {}
    mapy_ok = bool(klic) and prostredek == "auto"
    for a_id, a in mista.items():
        for b_id, b in mista.items():
            if a_id == b_id:
                continue
            klic_dvojice = f"{a_id}|{b_id}"
            if mapy_ok:
                try:
                    vysledek[klic_dvojice] = trasa_mapy(a, b, klic) + PARKOVANI_MIN
                    continue
                except (OSError, KeyError, ValueError):
                    mapy_ok = False  # API nedostupné nebo bez trasy → dál jen odhad
                    if info is not None:
                        info["mapy_nedostupne"] = True
            vysledek[klic_dvojice] = odhad_minut(a, b, prostredek)
    return vysledek


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="prikaz", required=True)
    g = sub.add_parser("geokoduj")
    g.add_argument("adresa")
    g.add_argument("--odpoved", help="uložená odpověď RÚIAN (JSON), když skript nemá síť")
    m = sub.add_parser("matice")
    m.add_argument("--mista", required=True)
    m.add_argument("--prostredek", choices=["auto", "mhd"], default="auto")
    m.add_argument("--klic-mapy")
    a = p.parse_args(argv)
    if a.prikaz == "geokoduj":
        try:
            data = json.loads(Path(a.odpoved).read_text(encoding="utf-8")) if a.odpoved else None
            v = geokoduj(a.adresa, data)
        except (OSError, ValueError, KeyError) as e:
            print(json.dumps({"chyba": f"RÚIAN nedostupný: {e}", "url": url_dotazu(a.adresa)}, ensure_ascii=False))
            return 2
        if v is None:
            print(json.dumps({"chyba": "adresa nenalezena nebo nejednoznačná"}, ensure_ascii=False))
            return 1
        print(json.dumps(v, ensure_ascii=False))
        return 0
    with open(a.mista, encoding="utf-8") as f:
        mista = json.load(f)
    info: dict = {}
    vysledek = matice(mista, a.prostredek, a.klic_mapy, info)
    if info.get("mapy_nedostupne"):
        print("Mapy.com nedostupné, dojezdy jsou odhad", file=sys.stderr)
    print(json.dumps(vysledek, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
