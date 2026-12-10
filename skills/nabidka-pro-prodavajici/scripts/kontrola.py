#!/usr/bin/env python3
"""
Kontrola aritmetiky tržního ocenění.

    python3 kontrola.py cisla.json

Skript nic neopravuje – jen vypíše, co spolu nesedí. Pouštěj ho dvakrát:
poprvé před sestavením podkladu, podruhé po úpravách od makléře. Když
někdo v podkladu přepíše jednu cenu, odvozené součty se samy nepřepočítají
a právě to tahle kontrola chytá.

Očekávaný tvar JSON je popsán v references/schema-cisel.md.
Všechny sekce jsou volitelné – kontroluje se jen to, co je vyplněné.
"""
import json
import sys
from datetime import date

OK, WARN, FAIL = "OK  ", "UPOZ", "CHYBA"
_results = []


def note(level, label, msg):
    _results.append((level, label, msg))


def kc(x):
    return f"{x:,.0f}".replace(",", " ") + " Kč"


def pct(x):
    return f"{x:+.2f} %".replace(".", ",")


def close(a, b, tol=1.0):
    return abs(a - b) <= tol


# ---------------------------------------------------------------- jednotky
def check_polozka(p, label):
    lo, hi = (p.get("rozpeti") or [None, None])[:2] or (None, None)
    stred = p.get("stred")
    nab = p.get("nabidka")

    if lo is not None and hi is not None and lo > hi:
        note(FAIL, label, f"rozpětí je obráceně: {kc(lo)} – {kc(hi)}")

    if stred is not None and lo is not None and hi is not None:
        if not (lo <= stred <= hi):
            note(FAIL, label, f"střed {kc(stred)} leží mimo rozpětí {kc(lo)}–{kc(hi)}")
        else:
            note(OK, label, f"střed {kc(stred)} je uvnitř rozpětí")

    if nab is not None and stred:
        up = (nab / stred - 1) * 100
        if nab < stred:
            note(FAIL, label, f"nabídková cena {kc(nab)} je NIŽŠÍ než střed odhadu {kc(stred)}")
        elif up > 6:
            note(WARN, label, f"nabídka je {pct(up)} nad středem – nad obvyklým vyjednávacím polštářem")
        else:
            note(OK, label, f"nabídka {kc(nab)} = {pct(up)} nad středem")


def check_jednotky(d):
    hlavni = d.get("jednotka")
    vedlejsi = d.get("vedlejsi_jednotky", [])
    if hlavni:
        check_polozka(hlavni, hlavni.get("nazev", "hlavní jednotka"))
    for v in vedlejsi:
        check_polozka(v, v.get("nazev", "vedlejší jednotka"))

    vse = ([hlavni] if hlavni else []) + list(vedlejsi)
    if not vse:
        return

    stredy = [p["stred"] for p in vse if p.get("stred") is not None]
    if len(stredy) == len(vse):
        s = sum(stredy)
        uveden = d.get("soucet_stredu")
        if uveden is None:
            note(OK, "součet středů", f"vypočteno {kc(s)}")
        elif close(uveden, s):
            note(OK, "součet středů", f"{kc(s)} sedí")
        else:
            note(FAIL, "součet středů", f"uvedeno {kc(uveden)}, ale součet je {kc(s)} (rozdíl {kc(uveden - s)})")

    los = [p["rozpeti"][0] for p in vse if p.get("rozpeti")]
    his = [p["rozpeti"][1] for p in vse if p.get("rozpeti")]
    if len(los) == len(vse):
        note(OK, "rozpětí celku", f"{kc(sum(los))} – {kc(sum(his))}")

    nabidky = [p["nabidka"] for p in vse if p.get("nabidka") is not None]
    if len(nabidky) == len(vse) and len(vse) > 1:
        s = sum(nabidky)
        note(OK, "součet nabídkových cen", kc(s))
        bal = (d.get("balicek") or {}).get("nabidka_celku")
        if bal is not None:
            sleva = (1 - bal / s) * 100
            if bal > s:
                note(FAIL, "cena balíčku", f"{kc(bal)} je VYŠŠÍ než součet samostatných nabídek {kc(s)}")
            elif sleva > 5:
                note(WARN, "cena balíčku", f"sleva {sleva:.2f} % je velká – zkontroluj záměr".replace(".", ","))
            else:
                note(OK, "cena balíčku", f"{kc(bal)} = sleva {sleva:.2f} % proti součtu {kc(s)}".replace(".", ","))


# ---------------------------------------------------------------- varianty
def check_varianty(d):
    index = {}
    if d.get("jednotka"):
        index[d["jednotka"].get("nazev")] = d["jednotka"]
    for v in d.get("vedlejsi_jednotky", []):
        index[v.get("nazev")] = v

    for var in d.get("varianty", []):
        nazev = var.get("nazev", "varianta")
        polozky = var.get("obsahuje", [])
        chybi = [p for p in polozky if p not in index]
        if chybi:
            note(FAIL, nazev, f"odkazuje na neznámé položky: {', '.join(chybi)}")
            continue
        s = sum(index[p].get("nabidka", 0) for p in polozky)
        uveden = var.get("cena")
        if uveden is None:
            note(OK, nazev, f"součet nabídkových cen {kc(s)}")
        elif close(uveden, s):
            note(OK, nazev, f"{kc(uveden)} sedí")
        else:
            note(WARN, nazev, f"uvedeno {kc(uveden)}, součet položek je {kc(s)} "
                              f"(rozdíl {kc(uveden - s)} – je to záměrná sleva?)")


# ---------------------------------------------------------------- plochy
def check_plochy(d):
    j = d.get("jednotka") or {}
    vnitrni = j.get("plocha_vnitrni_m2")
    venk = j.get("plocha_venkovni_m2")
    koef = j.get("koef_venkovni")
    if not (vnitrni and venk and koef):
        return
    lo, hi = (venk if isinstance(venk, list) else [venk, venk])[:2]
    vaz_lo = vnitrni + lo * koef
    vaz_hi = vnitrni + hi * koef
    note(OK, "vážená plocha",
         f"{vnitrni} m² + {lo}–{hi} m² × {koef} = {vaz_lo:.2f}–{vaz_hi:.2f} m²".replace(".", ","))

    uveden = j.get("plocha_vazena_m2")
    if uveden:
        u_lo, u_hi = (uveden if isinstance(uveden, list) else [uveden, uveden])[:2]
        if not (close(u_lo, vaz_lo, 0.05) and close(u_hi, vaz_hi, 0.05)):
            note(FAIL, "vážená plocha", f"v podkladu je {u_lo}–{u_hi} m², vychází {vaz_lo:.2f}–{vaz_hi:.2f} m²")

    podil = j.get("podil_na_spolecnych")
    if podil and j.get("plocha_z_podilu_m2"):
        note(WARN, "plocha z podílu",
             f"{j['plocha_z_podilu_m2']} m² je odvozeno z podílu {podil} – "
             "v dokumentu to musí být označené jako pracovní hodnota, ne jako změřená plocha")


# ---------------------------------------------------------------- zdroje
def check_zdroje(d):
    for z in d.get("zdroje", []):
        nazev = z.get("nazev", "zdroj")
        kc_m2, celkem, plocha = z.get("kc_m2"), z.get("celkem"), z.get("plocha_pouzita_m2")
        if kc_m2 and celkem and plocha:
            spocteno = kc_m2 * plocha
            if abs(spocteno - celkem) / celkem > 0.002:
                jednotkova = f"{kc_m2:,.0f}".replace(",", " ")
                note(WARN, nazev,
                     f"{jednotkova} Kč/m² × {plocha} m² = {kc(spocteno)}, ale uvedeno {kc(celkem)}. "
                     "Buď přepočítej, nebo v dokumentu nepodávej jedno jako výsledek druhého.")
            else:
                note(OK, nazev, "Kč/m² a celková částka spolu sedí")
        if z.get("typ") == "nabidkove" or z.get("nabidkove_ceny"):
            note(OK, nazev, "jde o nabídkové ceny – v dokumentu musí být uvedená výhrada")


# ---------------------------------------------------------------- provize
def check_provize(d):
    p = d.get("provize")
    if not p:
        return
    sazba = p.get("sazba_pct")
    dph = p.get("dph_pct", 21)
    zaklad = p.get("zaklad_cena")
    if not (sazba and zaklad):
        return
    s_dph = sazba * (1 + dph / 100)
    castka = zaklad * s_dph / 100

    uv_pct = p.get("uvedeno_pct_z_ceny")
    if uv_pct is not None and abs(uv_pct - s_dph) > 0.01:
        note(FAIL, "sazba s DPH", f"uvedeno {uv_pct} %, vychází {s_dph:.2f} %".replace(".", ","))
    else:
        note(OK, "sazba s DPH", f"{sazba} % + {dph} % DPH = {s_dph:.2f} % z kupní ceny".replace(".", ","))

    uv = p.get("uvedeno_celkem")
    if uv is None:
        note(OK, "provize", f"vypočteno {kc(castka)} vč. DPH")
    elif close(uv, castka, 2):
        note(OK, "provize", f"{kc(uv)} vč. DPH sedí")
    else:
        note(FAIL, "provize", f"uvedeno {kc(uv)}, vychází {kc(castka)} (rozdíl {kc(uv - castka)})")


# ---------------------------------------------------------------- harmonogram
def check_harmonogram(d):
    body = d.get("harmonogram", [])
    predchozi, predchozi_nazev = None, None
    for b in body:
        t = b.get("termin")
        nazev = b.get("milnik", "?")
        if not t:
            continue
        try:
            dt = date.fromisoformat(t)
        except ValueError:
            note(WARN, "harmonogram", f"„{nazev}“ nemá datum ve formátu RRRR-MM-DD ({t}) – nekontroluji pořadí")
            continue
        if predchozi and dt < predchozi:
            note(FAIL, "harmonogram", f"„{nazev}“ ({t}) je dříve než předchozí krok „{predchozi_nazev}“ ({predchozi})")
        predchozi, predchozi_nazev = dt, nazev
    if body and predchozi:
        n = len(body)
        slovo = "milník" if n == 1 else ("milníky" if n < 5 else "milníků")
        note(OK, "harmonogram", f"{n} {slovo}, poslední {predchozi}")


# ---------------------------------------------------------------- výstup
def main():
    if len(sys.argv) != 2:
        sys.exit("Použití: kontrola.py <cisla.json>")
    with open(sys.argv[1], encoding="utf-8") as f:
        d = json.load(f)

    for fn in (check_jednotky, check_varianty, check_plochy,
               check_zdroje, check_provize, check_harmonogram):
        fn(d)

    print("\nKONTROLA VÝPOČTŮ")
    print("=" * 72)
    for level, label, msg in _results:
        print(f"[{level}] {label}: {msg}")

    fails = sum(1 for r in _results if r[0] == FAIL)
    warns = sum(1 for r in _results if r[0] == WARN)
    print("=" * 72)
    print(f"{fails} chyb, {warns} upozornění, {len(_results) - fails - warns} v pořádku\n")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    main()
