#!/usr/bin/env python3
"""Rejstřík nemovitostí makléře: seznam, hledání, založení a uzavření složky.

Pracovní kořen je složka „Nemovitosti/“ (lze změnit volbou --koren). V ní leží
rejstřík nemovitosti.json a jedna složka na každou nemovitost. Rejstřík je zdroj
pravdy; skript ho při každém běhu srovná se složkami na disku.

Použití:
    python3 nemovitosti.py seznam [--vse] [--json]
    python3 nemovitosti.py najit "vinohradska"
    python3 nemovitosti.py zalozit --adresa "Vinohradská 12, Praha 2" --klient Novák --druh prodej [--typ byt]
    python3 nemovitosti.py uzavrit "Novák – Vinohradská 12"
    python3 nemovitosti.py zaznamenat "Novák – Vinohradská 12" --vystup oceneni

Na Google Disku pracuje skript s pracovní kopií (viz references/slozka.md): co je hotové
a kdy se naposledy pracovalo, si proto rejstřík pamatuje sám (`zaznamenat`), ne jen podle souborů.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

REJSTRIK = "nemovitosti.json"
DRUHY = {"prodej", "pronajem", "koupe", "investice", "jine"}
VYSTUPY = (
    ("pruzkum-trhu.json", "průzkum trhu"),
    ("oceneni.md", "ocenění"),
    ("nabidka", "náborová nabídka"),
    ("investice", "investice"),
    ("inzerat.md", "inzerát"),
    ("marketing", "marketing"),
)
ZAKAZANE_ZNAKY = re.compile(r'[\\/:*?"<>|]')


# ---------- rejstřík ----------


def dnes() -> str:
    """Dnešní datum v místním čase makléře."""
    return datetime.now(timezone.utc).astimezone().date().isoformat()


def _bez_diakritiky(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn").lower()


def nazev_slozky(adresa: str, klient: str) -> str:
    """„Příjmení – Ulice číslo“: z adresy se bere část před první čárkou."""
    ulice = adresa.split(",")[0].strip()
    nazev = f"{klient.strip()} – {ulice}" if klient.strip() else ulice
    nazev = re.sub(r"\s+", " ", ZAKAZANE_ZNAKY.sub("-", nazev)).strip().rstrip(". ")
    return nfc(nazev)


def nfc(text: str) -> str:
    """Jednotný zápis diakritiky; macOS může vracet názvy složek rozložené (NFD)."""
    return unicodedata.normalize("NFC", text)


def nacti(koren: Path) -> dict:
    cesta = koren / REJSTRIK
    if cesta.exists():
        with open(cesta, encoding="utf-8") as f:
            return json.load(f)
    return {"verze": 1, "nemovitosti": []}


def uloz(koren: Path, rejstrik: dict) -> None:
    koren.mkdir(parents=True, exist_ok=True)
    with open(koren / REJSTRIK, "w", encoding="utf-8") as f:
        json.dump(rejstrik, f, ensure_ascii=False, indent=2)
        f.write("\n")


def srovnej(koren: Path, rejstrik: dict) -> bool:
    """Doplní do rejstříku složky, které na disku jsou a v rejstříku chybí. Vrátí, zda se něco změnilo."""
    zname = {nfc(n["slozka"]) for n in rejstrik["nemovitosti"]}
    zmena = False
    if koren.exists():
        for slozka in sorted(p for p in koren.iterdir() if p.is_dir() and not p.name.startswith(".")):
            if nfc(slozka.name) not in zname:
                rejstrik["nemovitosti"].append(
                    {
                        "slozka": slozka.name,
                        "adresa": "",
                        "klient": "",
                        "druh": "jine",
                        "stav": "aktivni",
                        "zalozeno": dnes(),
                        "poznamka": "doplněno ze složky na disku",
                    }
                )
                zmena = True
    for n in rejstrik["nemovitosti"]:
        chybi = not (koren / n["slozka"]).exists()
        if n.get("chybi_na_disku") != chybi:
            n["chybi_na_disku"] = chybi
            zmena = True
    return zmena


def hotove(slozka: Path, ulozene: list[str] | None = None) -> list[str]:
    ulozene = ulozene or []
    return [nazev for soubor, nazev in VYSTUPY if nazev in ulozene or (slozka / soubor).exists()]


def posledni_zmena(slozka: Path) -> str | None:
    casy = [p.stat().st_mtime for p in slozka.rglob("*") if p.is_file()] if slozka.exists() else []
    return datetime.fromtimestamp(max(casy), tz=timezone.utc).astimezone().date().isoformat() if casy else None


def prehled(koren: Path, rejstrik: dict, vse: bool = False) -> list[dict]:
    radky = []
    for n in rejstrik["nemovitosti"]:
        if not vse and n.get("stav") == "uzavreno":
            continue
        slozka = koren / n["slozka"]
        zmena = max(filter(None, (n.get("posledni_zmena"), posledni_zmena(slozka))), default=None)
        radky.append({**n, "hotovo": hotove(slozka, n.get("hotovo")), "posledni_zmena": zmena})
    radky.sort(key=lambda r: r["posledni_zmena"] or "", reverse=True)
    return radky


def najit(rejstrik: dict, dotaz: str) -> list[dict]:
    slova = _bez_diakritiky(dotaz).split()
    vysledek = []
    for n in rejstrik["nemovitosti"]:
        text = _bez_diakritiky(" ".join(str(n.get(k, "")) for k in ("slozka", "adresa", "klient")))
        if all(s in text for s in slova):
            vysledek.append(n)
    return vysledek


def zalozit(koren: Path, adresa: str, klient: str, druh: str, typ: str = "") -> tuple[dict, bool]:
    """Založí složku a nemovitost.md. Když už existuje, vrátí ji a nic nepřepíše."""
    if druh not in DRUHY:
        raise ValueError(f"Neznámý druh „{druh}“; povolené: {', '.join(sorted(DRUHY))}.")
    if not adresa.strip():
        raise ValueError("Chybí adresa.")
    rejstrik = nacti(koren)
    srovnej(koren, rejstrik)
    nazev = nazev_slozky(adresa, klient)
    for n in rejstrik["nemovitosti"]:
        if nfc(n["slozka"]) == nazev:
            uloz(koren, rejstrik)
            return n, False
    slozka = koren / nazev
    slozka.mkdir(parents=True, exist_ok=True)
    karta = slozka / "nemovitost.md"
    if not karta.exists():
        karta.write_text(
            f"# {adresa.strip()}\n\n"
            f"- Druh: {druh}\n"
            f"- Typ: {typ or 'nezjištěno'}\n"
            f"- Klient: {klient.strip() or 'nezjištěno'}\n"
            f"- Založeno: {dnes()}\n",
            encoding="utf-8",
        )
    zaznam = {
        "slozka": nazev,
        "adresa": adresa.strip(),
        "klient": klient.strip(),
        "druh": druh,
        "typ": typ,
        "stav": "aktivni",
        "zalozeno": dnes(),
        "posledni_zmena": dnes(),
    }
    rejstrik["nemovitosti"].append(zaznam)
    uloz(koren, rejstrik)
    return zaznam, True


def uzavrit(koren: Path, slozka: str) -> dict:
    rejstrik = nacti(koren)
    for n in rejstrik["nemovitosti"]:
        if nfc(n["slozka"]) == nfc(slozka):
            n["stav"] = "uzavreno"
            uloz(koren, rejstrik)
            return n
    raise ValueError(f"Nemovitost „{slozka}“ v rejstříku není.")


def zaznamenat(koren: Path, slozka: str, vystup: str = "") -> dict:
    """Zapíše do rejstříku, že se na nemovitosti dnes pracovalo, a případně hotový výstup."""
    nazvy = {Path(soubor).stem: nazev for soubor, nazev in VYSTUPY}
    if vystup and vystup not in nazvy:
        raise ValueError(f"Neznámý výstup „{vystup}“; povolené: {', '.join(nazvy)}.")
    rejstrik = nacti(koren)
    for n in rejstrik["nemovitosti"]:
        if nfc(n["slozka"]) == nfc(slozka):
            n["posledni_zmena"] = dnes()
            if vystup and nazvy[vystup] not in n.setdefault("hotovo", []):
                n["hotovo"].append(nazvy[vystup])
            uloz(koren, rejstrik)
            return n
    raise ValueError(f"Nemovitost „{slozka}“ v rejstříku není.")


# ---------- výpis ----------


def tabulka(radky: list[dict]) -> str:
    if not radky:
        return "Zatím žádné nemovitosti."
    vystup = ["| # | Nemovitost | Druh | Hotovo | Poslední změna |", "|---|---|---|---|---|"]
    for i, r in enumerate(radky, start=1):
        nazev = r["slozka"] + (" (složka chybí)" if r.get("chybi_na_disku") else "")
        if r.get("stav") == "uzavreno":
            nazev += " (uzavřeno)"
        hotovo = ", ".join(r["hotovo"]) or "nic"
        vystup.append(f"| {i} | {nazev} | {r.get('druh', '')} | {hotovo} | {r['posledni_zmena'] or '–'} |")
    return "\n".join(vystup)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rejstřík nemovitostí makléře")
    parser.add_argument("--koren", default="Nemovitosti", help="pracovní kořen (výchozí ./Nemovitosti)")
    sub = parser.add_subparsers(dest="prikaz", required=True)
    p = sub.add_parser("seznam")
    p.add_argument("--vse", action="store_true", help="i uzavřené")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("najit")
    p.add_argument("dotaz")
    p = sub.add_parser("zalozit")
    p.add_argument("--adresa", required=True)
    p.add_argument("--klient", default="")
    p.add_argument("--druh", default="prodej")
    p.add_argument("--typ", default="")
    p = sub.add_parser("uzavrit")
    p.add_argument("slozka")
    p = sub.add_parser("zaznamenat")
    p.add_argument("slozka")
    p.add_argument("--vystup", default="", help="pruzkum-trhu, oceneni, nabidka, investice, inzerat nebo marketing")
    args = parser.parse_args(argv)
    koren = Path(args.koren)

    try:
        if args.prikaz == "seznam":
            rejstrik = nacti(koren)
            if srovnej(koren, rejstrik) and koren.exists():
                uloz(koren, rejstrik)
            radky = prehled(koren, rejstrik, args.vse)
            print(json.dumps(radky, ensure_ascii=False, indent=2) if args.json else tabulka(radky))
        elif args.prikaz == "najit":
            rejstrik = nacti(koren)
            srovnej(koren, rejstrik)
            nalezy = najit(rejstrik, args.dotaz)
            print(tabulka(prehled(koren, {"nemovitosti": nalezy}, vse=True)) if nalezy else "Nic nenalezeno.")
        elif args.prikaz == "zalozit":
            zaznam, nova = zalozit(koren, args.adresa, args.klient, args.druh, args.typ)
            stav = "Založeno" if nova else "Už existuje"
            print(f"{stav}: {koren / zaznam['slozka']}")
        elif args.prikaz == "uzavrit":
            zaznam = uzavrit(koren, args.slozka)
            print(f"Uzavřeno: {zaznam['slozka']}")
        elif args.prikaz == "zaznamenat":
            zaznam = zaznamenat(koren, args.slozka, args.vystup)
            print(f"Zaznamenáno: {zaznam['slozka']} ({', '.join(zaznam.get('hotovo', [])) or 'bez výstupu'})")
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main())
