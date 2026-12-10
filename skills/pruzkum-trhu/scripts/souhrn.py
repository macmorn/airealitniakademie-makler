#!/usr/bin/env python3
"""Souhrn průzkumu trhu z důkazního souboru pruzkum-trhu.json.

Spočítá mediány a rozpětí ceny za m², najde duplicity a vypíše, co nejde ověřit.
Nic nestahuje z webu a nic si nedomýšlí: pracuje jen s tím, co je v souboru.

Použití:
    python3 souhrn.py pruzkum-trhu.json          # souhrn v Markdownu
    python3 souhrn.py pruzkum-trhu.json --json   # stejný výsledek jako JSON
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date
from urllib.parse import urlsplit

DRUHY = {"prodej", "pronajem"}
BAZE = {"nabidka", "prodej_dolozeny"}
TYPY_PLOCHY = {"uzitna", "celkova", "podlahova", "zastavena", "pozemek"}
CIL_MIN, CIL_MAX = 5, 8
STARI_DNU = 60
TOLERANCE_PLOCHY_M2 = 1.0
TOLERANCE_CENY = 0.01

NAZEV_BAZE = {"nabidka": "nabídkové ceny", "prodej_dolozeny": "doložené prodeje"}
NAZEV_DRUHU = {"prodej": "Prodej", "pronajem": "Pronájem"}
NAZEV_PLOCHY = {
    "uzitna": "užitná",
    "celkova": "celková",
    "podlahova": "podlahová",
    "zastavena": "zastavěná",
    "pozemek": "pozemek",
}


class ChybaVstupu(ValueError):
    """Soubor nemá tvar, se kterým umíme počítat."""


# ---------- formáty ----------


def _mezery(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def kc(castka: float) -> str:
    return f"{_mezery(round(castka))} Kč"


def mil_kc(castka: float) -> str:
    return f"{castka / 1_000_000:.2f}".replace(".", ",")


def zaokrouhli(castka: float, krok: int) -> int:
    return int(round(castka / krok) * krok)


def datum_cz(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day}. {d.month}. {d.year}"


# ---------- načtení a kontrola ----------


def nacti(cesta: str) -> dict:
    with open(cesta, encoding="utf-8") as f:
        return json.load(f)


def _kontrola_vstupu(data: dict) -> None:
    for klic in ("datum", "subjekt", "inzeraty"):
        if klic not in data:
            raise ChybaVstupu(f"Chybí pole „{klic}“.")
    try:
        date.fromisoformat(data["datum"])
    except (TypeError, ValueError) as e:
        raise ChybaVstupu("Pole „datum“ musí být ve tvaru RRRR-MM-DD.") from e
    subjekt = data["subjekt"]
    if subjekt.get("typ_plochy") not in TYPY_PLOCHY:
        raise ChybaVstupu("Subjekt musí mít „typ_plochy“ ze slovníku (uzitna, celkova, podlahova …).")
    for i, inz in enumerate(data["inzeraty"], start=1):
        oznaceni = inz.get("id") or f"#{i}"
        for klic in ("id", "druh", "cenova_baze", "zarazeno"):
            if klic not in inz:
                raise ChybaVstupu(f"Inzerát {oznaceni}: chybí pole „{klic}“.")
        if inz["druh"] not in DRUHY:
            raise ChybaVstupu(f"Inzerát {oznaceni}: neznámý druh „{inz['druh']}“.")
        if inz["cenova_baze"] not in BAZE:
            raise ChybaVstupu(f"Inzerát {oznaceni}: neznámá cenová báze „{inz['cenova_baze']}“.")


# ---------- duplicity ----------


def _norm_url(url: str | None) -> str | None:
    if not url:
        return None
    casti = urlsplit(url.strip().lower())
    return f"{casti.netloc.removeprefix('www.')}{casti.path.rstrip('/')}"


def najdi_duplicity(inzeraty: list[dict]) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Vrátí (jisté, možné) dvojice ID.

    Jistá duplicita: stejný odkaz nebo stejné ID, nebo ji tak označil člověk (duplicita_s).
    Možná duplicita: stejná lokalita a dispozice, plocha do 1 m², cena do 1 %.
    """
    jiste: list[tuple[str, str]] = []
    mozne: list[tuple[str, str]] = []
    ids = {inz["id"] for inz in inzeraty}
    for i, a in enumerate(inzeraty):
        if a.get("duplicita_s") in ids:
            jiste.append((a["duplicita_s"], a["id"]))
        for b in inzeraty[i + 1 :]:
            if (a["id"], b["id"]) in jiste or (b["id"], a["id"]) in jiste:
                continue
            url_a, url_b = _norm_url(a.get("url")), _norm_url(b.get("url"))
            if a["id"] == b["id"] or (url_a and url_a == url_b):
                jiste.append((a["id"], b["id"]))
                continue
            if _podobne(a, b):
                mozne.append((a["id"], b["id"]))
    return jiste, mozne


def _podobne(a: dict, b: dict) -> bool:
    if a.get("druh") != b.get("druh"):
        return False
    if not a.get("lokalita") or (a.get("lokalita") or "").lower() != (b.get("lokalita") or "").lower():
        return False
    if a.get("dispozice") != b.get("dispozice"):
        return False
    pa, pb = a.get("plocha_m2"), b.get("plocha_m2")
    ca, cb = a.get("cena_kc"), b.get("cena_kc")
    if not (pa and pb and ca and cb):
        return False
    return abs(pa - pb) <= TOLERANCE_PLOCHY_M2 and abs(ca - cb) <= TOLERANCE_CENY * max(ca, cb)


# ---------- výpočet ----------


def _rozpeti(hodnoty: list[float]) -> tuple[float, float, float]:
    """Nízká / základní / vysoká hodnota: kvartily od 4 srovnání, jinak minimum a maximum."""
    serazene = sorted(hodnoty)
    median = statistics.median(serazene)
    if len(serazene) >= 4:
        q1, _, q3 = statistics.quantiles(serazene, n=4, method="inclusive")
        return q1, median, q3
    return serazene[0], median, serazene[-1]


def spocitej(data: dict) -> dict:
    _kontrola_vstupu(data)
    datum = date.fromisoformat(data["datum"])
    subjekt = data["subjekt"]
    inzeraty = data["inzeraty"]
    upozorneni: list[str] = []

    jiste, mozne = najdi_duplicity(inzeraty)
    vyrazene_duplicity = {b for _, b in jiste}
    for a, b in jiste:
        upozorneni.append(f"Inzerát {b} je duplicita inzerátu {a}; do výpočtu se nepočítá.")
    for a, b in mozne:
        upozorneni.append(f"Inzeráty {a} a {b} mohou být tatáž nemovitost; porovnejte fotky a půdorys.")

    skupiny: dict[tuple[str, str], list[dict]] = {}
    for inz in inzeraty:
        if not inz["zarazeno"] or inz["id"] in vyrazene_duplicity:
            continue
        oznaceni = inz["id"]
        if inz.get("typ_plochy") != subjekt["typ_plochy"]:
            upozorneni.append(
                f"Inzerát {oznaceni}: jiný typ plochy ({inz.get('typ_plochy') or 'neuveden'}) "
                f"než subjekt ({subjekt['typ_plochy']}); do výpočtu se nepočítá."
            )
            continue
        if not inz.get("cena_kc") or not inz.get("plocha_m2"):
            upozorneni.append(f"Inzerát {oznaceni}: chybí cena nebo plocha; do výpočtu se nepočítá.")
            continue
        _upozorneni_inzeratu(inz, subjekt, datum, upozorneni)
        skupiny.setdefault((inz["druh"], inz["cenova_baze"]), []).append(inz)

    vysledky = []
    for (druh, baze), clenove in sorted(skupiny.items()):
        vysledky.append(_skupina(druh, baze, clenove, subjekt, upozorneni))

    if not vysledky:
        upozorneni.append("Žádné zařazené srovnání nejde spočítat; souhrn neobsahuje čísla.")

    return {
        "datum": data["datum"],
        "subjekt": subjekt,
        "pocet_kandidatu": len(inzeraty),
        "pocet_zarazenych": sum(len(s["inzeraty"]) for s in vysledky),
        "skupiny": vysledky,
        "regionalni_kontext": data.get("regionalni_kontext", []),
        "kriteria": data.get("kriteria", []),
        "neovereno": data.get("neovereno", []),
        "upozorneni": upozorneni,
    }


def _upozorneni_inzeratu(inz: dict, subjekt: dict, datum: date, upozorneni: list[str]) -> None:
    oznaceni = inz["id"]
    if inz["druh"] == "prodej" and inz.get("cena_konecna") is not True:
        upozorneni.append(f"Inzerát {oznaceni}: není ověřeno, že cena zahrnuje provizi a DPH.")
    if not inz.get("fotky_prohlednute"):
        upozorneni.append(f"Inzerát {oznaceni}: fotky neověřeny.")
    if subjekt.get("vlastnictvi") and inz.get("vlastnictvi") and inz["vlastnictvi"] != subjekt["vlastnictvi"]:
        upozorneni.append(
            f"Inzerát {oznaceni}: jiné vlastnictví ({inz['vlastnictvi']}) než subjekt "
            f"({subjekt['vlastnictvi']}); bez doložené korekce zvažte vyřazení."
        )
    if inz.get("datum_pristupu"):
        stari = (datum - date.fromisoformat(inz["datum_pristupu"])).days
        if stari > STARI_DNU:
            upozorneni.append(f"Inzerát {oznaceni}: otevřen před {stari} dny; ověřte, zda je aktuální.")


def _skupina(druh: str, baze: str, clenove: list[dict], subjekt: dict, upozorneni: list[str]) -> dict:
    za_m2 = [inz["cena_kc"] / inz["plocha_m2"] for inz in clenove]
    nizka, zakladni, vysoka = _rozpeti(za_m2)
    n = len(clenove)
    nadpis = f"{NAZEV_DRUHU[druh]}, {NAZEV_BAZE[baze]}"
    if n < 4:
        upozorneni.append(f"{nadpis}: jen {n} srovnání; rozpětí je minimum–maximum, ne kvartily.")
    elif n < CIL_MIN:
        upozorneni.append(f"{nadpis}: {n} srovnání, cíl je {CIL_MIN}–{CIL_MAX}; rozpětí berte jako hrubé.")
    projekty = [inz.get("projekt") for inz in clenove if inz.get("projekt")]
    for projekt in set(projekty):
        if projekty.count(projekt) * 2 > n:
            upozorneni.append(f"{nadpis}: víc než polovina srovnání je z projektu „{projekt}“.")

    krok_m2, krok_celkem = (100, 10_000) if druh == "prodej" else (1, 100)
    za_m2_zaokr = {
        "nizka": zaokrouhli(nizka, krok_m2),
        "zakladni": zaokrouhli(zakladni, krok_m2),
        "vysoka": zaokrouhli(vysoka, krok_m2),
    }
    plocha = subjekt.get("plocha_m2")
    pro_subjekt = None
    if plocha:
        pro_subjekt = {k: zaokrouhli(v * plocha, krok_celkem) for k, v in zip(za_m2_zaokr, (nizka, zakladni, vysoka))}
    return {
        "druh": druh,
        "cenova_baze": baze,
        "pocet": n,
        "za_m2": za_m2_zaokr,
        "pro_subjekt": pro_subjekt,
        "inzeraty": [inz["id"] for inz in clenove],
    }


# ---------- výpis ----------


def markdown(v: dict) -> str:
    s = v["subjekt"]
    radky = [f"# Průzkum trhu k {datum_cz(v['datum'])}", ""]
    popis = ", ".join(str(x) for x in (s.get("typ"), s.get("dispozice"), s.get("lokalita")) if x)
    if s.get("plocha_m2"):
        popis += f", {str(s['plocha_m2']).replace('.', ',')} m² ({NAZEV_PLOCHY[s['typ_plochy']]})"
    radky += [f"Subjekt: {popis}", ""]
    radky.append(f"Kandidátů prověřeno: {v['pocet_kandidatu']}, do výpočtu zařazeno: {v['pocet_zarazenych']}.")
    radky.append("")
    for g in v["skupiny"]:
        jednotka = "Kč/m²" if g["druh"] == "prodej" else "Kč/m² měsíčně"
        radky.append(f"## {NAZEV_DRUHU[g['druh']]}: {NAZEV_BAZE[g['cenova_baze']]} ({g['pocet']} srovnání)")
        radky.append("")
        radky.append("| | Nízká | Základní (medián) | Vysoká |")
        radky.append("|---|---|---|---|")
        m = g["za_m2"]
        radky.append(f"| {jednotka} | {_mezery(m['nizka'])} | {_mezery(m['zakladni'])} | {_mezery(m['vysoka'])} |")
        p = g["pro_subjekt"]
        if p and g["druh"] == "prodej":
            radky.append(
                f"| Pro subjekt | {mil_kc(p['nizka'])} mil. Kč | {mil_kc(p['zakladni'])} mil. Kč "
                f"| {mil_kc(p['vysoka'])} mil. Kč |"
            )
        elif p:
            radky.append(f"| Pro subjekt, měsíčně | {kc(p['nizka'])} | {kc(p['zakladni'])} | {kc(p['vysoka'])} |")
        radky.append("")
        if g["cenova_baze"] == "nabidka" and g["druh"] == "prodej":
            radky += ["Jde o nabídkové ceny, ne o ceny, za které se prodalo.", ""]
        elif g["cenova_baze"] == "nabidka":
            radky += ["Jde o nabízené nájemné bez služeb, ne o sjednané nájemní smlouvy.", ""]
    if v["kriteria"]:
        radky.append("## Jak se rozšiřovalo hledání")
        radky += [f"- {k.get('zmena', '')}: {k.get('duvod', '')}" for k in v["kriteria"]]
        radky.append("")
    if v["regionalni_kontext"]:
        radky.append("## Regionální kontext")
        for r in v["regionalni_kontext"]:
            radky.append(
                f"- {r.get('ukazatel', '')}: {r.get('hodnota', '')} ({r.get('zdroj', '')}, {r.get('obdobi', '')})"
            )
        radky.append("")
    neovereno = v["upozorneni"] + v["neovereno"]
    if neovereno:
        radky.append("## Co nejde ověřit nebo vyžaduje pozornost")
        radky += [f"- {u}" for u in neovereno]
        radky.append("")
    return "\n".join(radky)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Souhrn průzkumu trhu z pruzkum-trhu.json")
    parser.add_argument("soubor")
    parser.add_argument("--json", action="store_true", help="vypsat výsledek jako JSON")
    parser.add_argument("--vystup", help="uložit výsledek do souboru (UTF-8) místo výpisu")
    args = parser.parse_args(argv)
    try:
        vysledek = spocitej(nacti(args.soubor))
    except (OSError, json.JSONDecodeError, ChybaVstupu) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 2
    text = json.dumps(vysledek, ensure_ascii=False, indent=2) if args.json else markdown(vysledek)
    if args.vystup:
        with open(args.vystup, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main())
