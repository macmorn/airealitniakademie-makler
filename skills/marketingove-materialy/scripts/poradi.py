"""Kontrola výběru a pořadí fotek do inzerátu (marketing/fotky.json).

Hlídá pravidla portálů (Sreality, Bezrealitky), pokrytí a počty a vypíše názvy souborů
pro fotky/upravene/ v pořadí inzerátu. Počítá skript, ne model.

    python3 poradi.py "<složka>/marketing/fotky.json"

Výstup je JSON: chyby, upozornění, názvy. Kód 0 = bez chyb, 1 = chyby, 2 = špatný vstup.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

TYPY = {"interier", "exterier", "pudorys", "penb", "mapa", "kolaz", "jine"}
NE_NA_TITUL = {"pudorys", "penb", "mapa", "kolaz"}
# Doporučené rozpětí počtu fotek podle druhu nemovitosti (orientační, viz references/fotky.md).
ROZPETI = {"byt": (12, 25), "dum": (25, 40), "pozemek": (8, 15), "pronajem": (8, 20)}


def slug(text: str) -> str:
    bez = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", bez.lower()).strip("-") or "fotka"


def kontroluj(data: dict) -> dict:
    chyby: list[str] = []
    upozorneni: list[str] = []
    fotky = data.get("fotky")
    if not isinstance(fotky, list) or not fotky:
        return {"chyby": ["Ve výběru nejsou žádné fotky."], "upozorneni": [], "nazvy": []}

    fotky = sorted(fotky, key=lambda f: f.get("poradi", 0))
    poradi = [f.get("poradi") for f in fotky]
    if poradi != list(range(1, len(fotky) + 1)):
        chyby.append("Pořadí musí být čísla 1, 2, 3 … bez mezer a opakování.")

    for f in fotky:
        if f.get("typ") not in TYPY:
            chyby.append(f"Fotka {f.get('poradi')}: neznámý typ „{f.get('typ')}“ (povolené: {', '.join(sorted(TYPY))}).")

    soubory = [f.get("soubor") for f in fotky]
    for s in sorted({s for s in soubory if soubory.count(s) > 1}):
        chyby.append(f"Soubor {s} je ve výběru víckrát; portály duplicitní fotky odmítají.")

    typy = [f.get("typ") for f in fotky]
    if typy[0] in NE_NA_TITUL:
        chyby.append("Titulní fotka musí ukazovat nemovitost; půdorys, PENB, mapa ani koláž na 1. místo nepatří.")
    for i, t in enumerate(typy, start=1):
        if t == "penb" and i < 3:
            chyby.append("Štítek PENB smí být nejdřív na 3. pozici (Sreality).")

    nemovitost = [f.get("typ") for f in fotky if f.get("typ") in ("interier", "exterier") and not f.get("vizualizace")]
    if len(nemovitost) < 3:
        chyby.append("Sreality chce aspoň 3 fotky nemovitosti.")
    elif len(nemovitost) < 5:
        upozorneni.append("Bezrealitky chce aspoň 5 fotek.")
    druh = data.get("druh_nemovitosti", "")
    if druh != "pozemek":
        if "interier" not in typy:
            chyby.append("Chybí fotka interiéru (Sreality chce interiér i exteriér).")
        if "exterier" not in typy:
            chyby.append("Chybí fotka exteriéru (Sreality chce interiér i exteriér).")

    if druh in ROZPETI:
        od, do = ROZPETI[druh]
        if len(nemovitost) < od:
            upozorneni.append(f"{len(nemovitost)} fotek je na {druh} málo; obvykle {od}–{do}.")
        elif len(nemovitost) > do:
            upozorneni.append(f"{len(nemovitost)} fotek je na {druh} hodně; obvykle {od}–{do}, slabší vyřaďte.")

    podle_poradi = {f.get("poradi"): f for f in fotky}
    if fotky[0].get("vizualizace"):
        chyby.append("Titulní fotka nesmí být vizualizace; na 1. místo patří skutečný stav.")
    for f in fotky:
        if not f.get("vizualizace"):
            continue
        orig = podle_poradi.get(f.get("original"))
        if orig is None or orig.get("vizualizace"):
            chyby.append(f"Vizualizace na pozici {f.get('poradi')} nemá ve výběru originál (pole „original“ = pořadí originálu).")
        elif orig.get("poradi") != f.get("poradi") - 1:
            upozorneni.append(f"Vizualizace na pozici {f.get('poradi')} nestojí hned za originálem (pozice {orig.get('poradi')}).")
        upozorneni.append(f"Fotka {f.get('poradi')} ({f.get('mistnost', '')}) je vizualizace: stažená kopie s popiskem (Přidat popisek) a věta „Ilustrační vizualizace“ v textu webu a příspěvků.")

    sirka = max(2, len(str(len(fotky))))
    nazvy = []
    for f in fotky:
        pripona = Path(f.get("soubor") or "x.jpg").suffix.lower() or ".jpg"
        jmeno = slug(f.get("mistnost") or f.get("typ") or "") + ("-vizualizace" if f.get("vizualizace") else "")
        nazvy.append({"poradi": f.get("poradi"), "nazev": f"{f.get('poradi', 0):0{sirka}d}-{jmeno}{pripona}"})

    return {"chyby": chyby, "upozorneni": upozorneni, "nazvy": nazvy}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as chyba:
        print(json.dumps({"chyby": [f"Soubor nejde přečíst: {chyba}"]}, ensure_ascii=False))
        return 2
    vysledek = kontroluj(data)
    print(json.dumps(vysledek, ensure_ascii=False, indent=2))
    return 1 if vysledek["chyby"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
