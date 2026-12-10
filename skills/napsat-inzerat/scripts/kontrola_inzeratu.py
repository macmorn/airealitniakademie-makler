#!/usr/bin/env python3
"""Kontrola inzerátu před zveřejněním: povinná pole, styl textu, délka a typografie.

Nic neodesílá a nic nedomýšlí. Chyby (CHYBA) je třeba opravit, upozornění (UPOZ)
opravit nebo vysvětlit makléři.

Použití:
    python3 kontrola_inzeratu.py inzerat.json             # výpis kontroly
    python3 kontrola_inzeratu.py inzerat.json --opravit   # navíc popis s nezlomitelnými mezerami
"""

from __future__ import annotations

import argparse
import json
import re
import sys

MAX_POPIS = 3000
NBSP = " "
PENB_TRIDY = set("ABCDEFG")
TYPY_PLOCHY = {"uzitna", "celkova", "podlahova", "zastavena", "pozemek"}
DILCI_PLOCHY = {"balkon", "lodzie", "terasa", "sklep", "zahrada", "garaz"}
ZDROJE_TYPU = {"kolaudace", "katastr"}

ZKRATKY = {
    "PENB",
    "SVJ",
    "OV",
    "DV",
    "MHD",
    "LV",
    "NP",
    "PP",
    "DPH",
    "IČ",
    "IČO",
    "RK",
    "ČR",
    "WC",
    "TV",
    "ČOV",
    "DIČ",
    "OZ",
    "ZŠ",
    "MŠ",
    "SŠ",
    "ČD",
    "ČSOB",
    "KB",
    "RD",
    "EU",
    "GPS",
}
ROZKAZY = (
    "přijďte",
    "volejte",
    "zavolejte",
    "neváhejte",
    "kontaktujte",
    "navštivte",
    "pospěšte",
    "rezervujte",
    "kupte",
    "nenechte",
    "objednejte",
    "pište",
    "napište",
    "domluvte",
)
PRAZDNE_FRAZE = ("přijďte se podívat", "nenechte si ujít", "jedinečná příležitost", "skvělá investice")
ZAKAZANE_CENY = (
    (r"info\s+v\s+rk", "„info v RK“"),
    (r"cena\s+na\s+vyžádání", "„cena na vyžádání“"),
    (r"\+\s*provize", "„+ provize“"),
    (r"\bbez\s+provize\b", "„bez provize“"),
    (r"\bzdarma\b", "„zdarma“"),
)
DISKRIMINACE = (
    r"\bcizinc\w*",
    r"\bromov\w*",
    r"\bromům\b",
    r"\bpouze\s+(pro\s+)?čech\w*",
    r"\bjen\s+(pro\s+)?čech\w*",
    r"\bbez\s+dětí\b",
    r"\bpouze\s+pro\s+(ženy|muže)\b",
    r"\bjen\s+pro\s+(ženy|muže)\b",
    r"\bdo\s+\d{2}\s+let\b",
    r"\bpouze\s+(pro\s+)?(svobodn|bezdětn)\w*",
    r"\bnevhodné\s+pro\s+rodiny\b",
)
PREDLOZKY = "vVkKsSzZoOuUaAiI"
HODNOTICI = ("unikátn", "luxusn", "jedinečn", "úžasn", "dokonal", "perfektn", "exkluzivn", "fantastick", "nádhern")
NEJ_FAKTY = ("nejbližší", "nejméně", "nejvýše", "nejdéle", "nejpozději", "nejdříve")


class Vysledek:
    def __init__(self) -> None:
        self.polozky: list[tuple[str, str]] = []

    def chyba(self, text: str) -> None:
        self.polozky.append(("CHYBA", text))

    def upozorneni(self, text: str) -> None:
        self.polozky.append(("UPOZ", text))

    @property
    def chyby(self) -> list[str]:
        return [t for u, t in self.polozky if u == "CHYBA"]

    @property
    def upozorneni_seznam(self) -> list[str]:
        return [t for u, t in self.polozky if u == "UPOZ"]


# ---------- pomocné ----------


def platne_ic(ic: str) -> bool:
    """IČ: 8 číslic, poslední je kontrolní (váhy 8 až 2, modulo 11)."""
    if not re.fullmatch(r"\d{8}", ic or ""):
        return False
    soucet = sum(int(c) * v for c, v in zip(ic[:7], range(8, 1, -1)))
    zbytek = soucet % 11
    kontrolni = 1 if zbytek == 0 else 0 if zbytek == 1 else 11 - zbytek
    return int(ic[7]) == kontrolni


def nezlomitelne_mezery(text: str) -> str:
    """Za jednopísmennou předložku nebo spojku vloží nezlomitelnou mezeru."""
    return re.sub(rf"(?<![\w])([{PREDLOZKY}]) ", rf"\1{NBSP}", text)


def _slova_versalkami(text: str) -> list[str]:
    slova = re.findall(r"\b[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]{3,}\b", text)
    return [s for s in slova if s not in ZKRATKY]


# ---------- kontroly ----------


def kontroluj(d: dict) -> Vysledek:
    v = Vysledek()
    _povinna_pole(d, v)
    _cena(d, v)
    _penb(d, v)
    _zprostredkovatel(d, v)
    _plochy(d, v)
    _popis(d, v)
    return v


def _povinna_pole(d: dict, v: Vysledek) -> None:
    if d.get("druh") not in {"prodej", "pronajem", "drazba", "podil"}:
        v.chyba("Druh nabídky chybí nebo není ze slovníku (prodej, pronajem, drazba, podil).")
    if not d.get("typ"):
        v.chyba("Chybí typ nemovitosti.")
    if d.get("typ_zdroj") not in ZDROJE_TYPU:
        v.upozorneni(
            "Typ nemovitosti není doložen kolaudací ani katastrem; ověřte ho (rekreační objekt není rodinný dům)."
        )
    if d.get("typ") == "byt" and not d.get("dispozice"):
        v.chyba("U bytu chybí dispozice.")
    if d.get("typ") == "byt" and not d.get("vlastnictvi"):
        v.chyba("U bytu chybí vlastnictví (osobní / družstevní).")
    if d.get("druh") == "podil" and not d.get("podil"):
        v.chyba("U podílu chybí zlomek (např. 1/2).")
    if d.get("druh") == "pronajem" and not d.get("datum_nastehovani"):
        v.chyba("U pronájmu chybí datum nastěhování.")
    if d.get("vlastnictvi") == "druzstevni" and d.get("prevod_do_ov") is None:
        v.upozorneni("U družstevního bytu uveďte, zda je možný převod do osobního vlastnictví.")
    if d.get("smlouva_podepsana") is not True:
        v.upozorneni("Není potvrzeno, že je podepsaná smlouva o realitním zprostředkování; inzerát na ní stojí.")


def _cena(d: dict, v: Vysledek) -> None:
    cena = d.get("cena_kc")
    if not isinstance(cena, (int, float)) or cena <= 0:
        v.chyba("Chybí cena v Kč (jedna konkrétní částka).")
    elif d.get("druh") != "pronajem" and d.get("cena_konecna") is not True:
        v.chyba("Cena musí být konečná: včetně provize a DPH. Potvrďte to polem cena_konecna.")
    text = " ".join(str(d.get(k) or "") for k in ("poznamka_k_cene", "popis")).lower()
    for vzor, nazev in ZAKAZANE_CENY:
        if re.search(vzor, text):
            v.chyba(f"Text obsahuje {nazev}; portály vyžadují jednu konečnou cenu.")


def _penb(d: dict, v: Vysledek) -> None:
    penb = d.get("penb") or {}
    if penb.get("vyjimka"):
        v.upozorneni(f"PENB: výjimka ({penb['vyjimka']}); zákon pro ni nemá pevné znění, uveďte důvod v inzerátu.")
        return
    trida = (penb.get("trida") or "").upper()
    if trida not in PENB_TRIDY:
        v.chyba("Chybí třída PENB (A–G). Bez grafické části průkazu se uvádí G (§ 7a zák. 406/2000 Sb.).")
        return
    if penb.get("prukaz_dodan") is False:
        if trida != "G":
            v.chyba("Grafická část průkazu nebyla dodána, proto se uvádí třída G.")
        return
    if not penb.get("vyhlaska"):
        v.upozorneni("U PENB doplňte vyhlášku (148/2007, 78/2013, 264/2020).")


def _zprostredkovatel(d: dict, v: Vysledek) -> None:
    z = d.get("zprostredkovatel") or {}
    if not z.get("jmeno"):
        v.chyba("Chybí jméno nebo firma zprostředkovatele.")
    ic = str(z.get("ic") or "")
    if not re.fullmatch(r"\d{8}", ic):
        v.chyba("IČ zprostředkovatele musí mít 8 číslic.")
    elif not platne_ic(ic):
        v.chyba(f"IČ {ic} nemá platnou kontrolní číslici; ověřte ho v ARES.")


def _plochy(d: dict, v: Vysledek) -> None:
    plochy = d.get("plochy") or {}
    hlavni = d.get("plocha_hlavni_typ")
    if hlavni not in TYPY_PLOCHY or not plochy.get(hlavni):
        v.chyba("Chybí hlavní plocha s typem (užitná / celková / podlahová …).")
        return
    nezname = set(plochy) - TYPY_PLOCHY - DILCI_PLOCHY
    if nezname:
        v.upozorneni(f"Neznámé druhy ploch: {', '.join(sorted(nezname))}.")
    dilci = sum(x for k, x in plochy.items() if k in DILCI_PLOCHY and isinstance(x, (int, float)))
    if dilci:
        soucet = plochy[hlavni] + dilci
        for cislo in re.findall(r"(\d+(?:[,.]\d+)?)\s?m²", d.get("popis") or ""):
            if abs(float(cislo.replace(",", ".")) - soucet) < 0.05:
                v.chyba(f"Popis uvádí {cislo} m², což je součet hlavní a dílčích ploch; plochy se nesčítají.")


def _popis(d: dict, v: Vysledek) -> None:
    popis = d.get("popis") or ""
    if not popis.strip():
        v.chyba("Chybí popis.")
        return
    delka = len(popis)
    if delka > MAX_POPIS:
        v.chyba(f"Popis má {delka} znaků, Sreality přijme nejvýš {MAX_POPIS}.")
    maly = popis.lower()
    if "!" in popis:
        v.chyba("Popis obsahuje vykřičník.")
    if "?" in popis:
        v.chyba("Popis obsahuje otázku.")
    if re.search(r"\batd\.", maly):
        v.chyba("Popis obsahuje „atd.“; vyjmenujte, co tam je.")
    versalky = _slova_versalkami(popis)
    if versalky:
        v.chyba(f"Slova velkými písmeny: {', '.join(sorted(set(versalky)))}.")
    for slovo in ROZKAZY:
        if re.search(rf"\b{slovo}\b", maly):
            v.chyba(f"Rozkazovací způsob: „{slovo}“. Popis má jen popisovat.")
    for fraze in PRAZDNE_FRAZE:
        if fraze in maly:
            v.chyba(f"Prázdná fráze: „{fraze}“.")
    nej = [s for s in re.findall(r"\bnej\w+", maly) if not s.startswith(NEJ_FAKTY)]
    nej += [s for s in re.findall(r"\b\w+", maly) if s.startswith(HODNOTICI)]
    if nej:
        v.upozorneni(f"Superlativy: {', '.join(sorted(set(nej)))}. Nechte je jen, když jde o ověřitelný fakt.")
    if re.search(r"https?://|www\.|\S+@\S+\.\w+", popis):
        v.chyba("Popis obsahuje odkaz nebo e-mail; kontakty patří do kontaktního pole.")
    if re.search(r"(?<!\d)(?<!\d )(\+420\s?)?[2-9]\d{2}\s?\d{3}\s?\d{3}\b(?!\s?Kč)", popis):
        v.chyba("Popis obsahuje telefonní číslo; kontakty patří do kontaktního pole.")
    for vzor in DISKRIMINACE:
        nalez = re.search(vzor, maly)
        if nalez:
            v.chyba(
                f"Možná diskriminace: „{nalez.group(0)}“. Vylučovat zájemce podle národnosti, věku, "
                "rodiny, pohlaví a dalších znaků nelze ani na přání vlastníka."
            )
    if re.search(rf"(?<![\w])[{PREDLOZKY}] ", popis):
        v.upozorneni("Za jednopísmennými předložkami chybí nezlomitelná mezera; použijte --opravit.")
    if d.get("jmeno_vlastnika") and d["jmeno_vlastnika"].lower() in maly:
        v.chyba("Popis obsahuje jméno vlastníka.")


# ---------- výstup ----------


def vypis(v: Vysledek, d: dict) -> str:
    radky = ["KONTROLA INZERÁTU", "=" * 60]
    for uroven, text in v.polozky:
        radky.append(f"[{uroven:5}] {text}")
    if not v.polozky:
        radky.append("[OK   ] Vše v pořádku.")
    radky.append("=" * 60)
    radky.append(
        f"{len(v.chyby)} chyb, {len(v.upozorneni_seznam)} upozornění, popis {len(d.get('popis') or '')} / {MAX_POPIS} znaků"
    )
    return "\n".join(radky)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kontrola inzerátu před zveřejněním")
    parser.add_argument("soubor")
    parser.add_argument("--opravit", action="store_true", help="vypsat popis s nezlomitelnými mezerami")
    args = parser.parse_args(argv)
    try:
        with open(args.soubor, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 2
    v = kontroluj(d)
    print(vypis(v, d))
    if args.opravit and d.get("popis"):
        print("\nPOPIS S NEZLOMITELNÝMI MEZERAMI\n")
        print(nezlomitelne_mezery(d["popis"]))
    return 1 if v.chyby else 0


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main())
