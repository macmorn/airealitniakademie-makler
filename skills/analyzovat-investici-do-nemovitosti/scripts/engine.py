#!/usr/bin/env python3
"""Výpočetní jádro investiční analýzy nemovitosti (fáze 1: byt, dlouhodobý nájem, FO § 9).

Použití:
  python engine.py karta  karta.json                      -> ukazatele karty bez financování (krok A)
  python engine.py analyza karta.json profil.json -o out.json [--scenare scenare.json]   (krok B)

Všechny peněžní částky v Kč, sazby desetinně (0.05 = 5 %). Model je měsíční, daň se počítá
po kalendářních letech a platí se v dubnu následujícího roku. Viz references/metodika-vypoctu.md.
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STARI_DAT_DNI = 60

# ---------------------------------------------------------------- pomocné funkce


def nacti(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_path(d, path, default=None):
    cur = d
    for p in path.split("."):
        if isinstance(cur, list):
            cur = next((x for x in cur if isinstance(x, dict) and x.get("id") == p), None)
        elif isinstance(cur, dict):
            cur = cur.get(p)
        else:
            return default
        if cur is None:
            return default
    return cur


def set_path(d, path, value):
    parts = path.split(".")
    cur = d
    for p in parts[:-1]:
        if isinstance(cur, list):
            cur = next(x for x in cur if isinstance(x, dict) and x.get("id") == p)
        else:
            cur = cur.setdefault(p, {})
    cur[parts[-1]] = value


def add_months(d, m):
    y = d.year + (d.month - 1 + m) // 12
    mo = (d.month - 1 + m) % 12 + 1
    return dt.date(y, mo, 1)


def anuita(L, i_m, n):
    if n <= 0 or L <= 0:
        return 0.0
    if abs(i_m) < 1e-12:
        return L / n
    return L * i_m / (1 - (1 + i_m) ** (-n))


def npv_m(rate_m, flows):
    return sum(cf / (1 + rate_m) ** t for t, cf in enumerate(flows))


def irr_mesicni(flows):
    """Měsíční IRR bisekcí. Vrací (r_m, poznámka). None pokud řešení neexistuje."""
    if not any(f < 0 for f in flows) or not any(f > 0 for f in flows):
        return None, "toky nemají kladnou i zápornou část"
    znaminka = sum(1 for a, b in zip(flows, flows[1:]) if a * b < 0 and a != 0 and b != 0)
    lo, hi = -0.99, 1.0
    f_lo, f_hi = npv_m(lo, flows), npv_m(hi, flows)
    if f_lo * f_hi > 0:
        return None, "IRR v rozsahu nenalezeno"
    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = npv_m(mid, flows)
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    pozn = "více změn znaménka – IRR nemusí být jednoznačné, viz NPV" if znaminka > 1 else ""
    return (lo + hi) / 2, pozn


def rocni(r_m):
    return None if r_m is None else (1 + r_m) ** 12 - 1


def bisekce(fn, lo, hi, cil=0.0, iterace=60, rostouci=None):
    """Najde x s fn(x)=cil. Vrací None, když na intervalu není změna znaménka."""
    a, b = fn(lo) - cil, fn(hi) - cil
    if a is None or b is None:
        return None
    if a == 0:
        return lo
    if b == 0:
        return hi
    if a * b > 0:
        return None
    for _ in range(iterace):
        mid = (lo + hi) / 2
        m = fn(mid) - cil
        if a * m <= 0:
            hi, b = mid, m
        else:
            lo, a = mid, m
    return (lo + hi) / 2


# ---------------------------------------------------------------- příprava vstupů

VYCHOZI_STRES = {
    "zakladni": {"nazev": "Základní", "uroven": "zakladni"},
    "nepriznivy": {"nazev": "Nepříznivý", "uroven": "nizky", "rekonstrukce_nasobek": 1.15,
                   "sazba_po_fixaci_plus": 0.01},
    "priznivy": {"nazev": "Příznivý", "uroven": "vysoky", "sazba_po_fixaci_plus": -0.005},
    "bez_rustu_ceny": {"nazev": "Bez růstu ceny", "uroven": "zakladni", "rust_cen": 0.0},
    "kombinovany_stres": {"nazev": "Kombinovaný stres", "uroven": "zakladni", "najem_nasobek": 0.9,
                          "mesice_bez_inkasa": 3, "sazba_po_fixaci_plus": 0.02,
                          "rekonstrukce_nasobek": 1.2, "hodnota_nasobek": 0.85},
}

UROVNE = {  # (klíč rozpětí nájmu/růstu, klíč hodnoty, klíč neobsazenosti)
    "nizky": ("nizky", "nizka", "vysoka"),
    "zakladni": ("zakladni", "zakladni", "zakladni"),
    "vysoky": ("vysoky", "vysoka", "nizka"),
}


def rozpeti(obj, klic):
    """Vrátí hodnotu z rozpětí {nizky/zakladni/vysoky} i když je zadáno jen číslo."""
    if obj is None:
        return None
    if isinstance(obj, (int, float)):
        return float(obj)
    for k in (klic, klic.replace("a", "y") if klic.endswith("a") else klic.replace("y", "a")):
        if k in obj and obj[k] is not None:
            return float(obj[k])
    for k in ("zakladni",):
        if obj.get(k) is not None:
            return float(obj[k])
    return None


def priprav(karta, profil):
    """Sloučí kartu a profil, doplní výchozí hodnoty a vrátí (vstupy, vychozi, prepisy, chyby)."""
    karta = copy.deepcopy(karta)
    vychozi, prepisy, chyby, varovani = [], [], [], []

    for cesta, hodnota in (profil.get("prepisy") or {}).items():
        puvodni = get_path(karta, cesta)
        set_path(karta, cesta, hodnota)
        prepisy.append({"pole": cesta, "z_karty": puvodni, "pro_analyzu": hodnota})

    var_id = profil.get("varianta") or karta.get("zakladni_varianta")
    varianty = karta.get("varianty") or []
    if not varianty:
        chyby.append("Karta neobsahuje žádnou variantu záměru.")
        return None, vychozi, prepisy, chyby, varovani
    var = next((v for v in varianty if v.get("id") == var_id), None)
    if var is None:
        var = varianty[0]
        vychozi.append({"pole": "varianta", "hodnota": var.get("nazev"), "duvod": "nezadáno – první varianta karty"})
    elif not profil.get("varianta"):
        vychozi.append({"pole": "varianta", "hodnota": var.get("nazev"), "duvod": "základní varianta karty"})

    cena = profil.get("kupni_cena")
    if cena is None:
        cena = karta.get("inzerovana_cena")
        vychozi.append({"pole": "kupní cena", "hodnota": cena, "duvod": "inzerovaná cena z karty"})
    if not cena:
        chyby.append("Chybí kupní cena (ani v profilu, ani v kartě).")

    kapital = profil.get("kapital")
    if kapital is None:
        chyby.append("Chybí vlastní kapitál investora (povinné pole profilu).")

    u = dict(profil.get("uver") or {})
    pouzit = u.get("pouzit", bool(u.get("ltv") or u.get("castka")))
    if not profil.get("uver"):
        vychozi.append({"pole": "financování", "hodnota": "bez úvěru", "duvod": "nezadáno"})
    if pouzit:
        zastava = u.get("zastavni_hodnota") or cena
        if u.get("castka") is not None:
            vyse = float(u["castka"])
        else:
            vyse = float(u.get("ltv", 0.7)) * min(zastava, cena) if zastava else 0
            if u.get("ltv") is None:
                vychozi.append({"pole": "LTV", "hodnota": 0.7, "duvod": "nezadáno – limit ČNB pro investiční úvěr"})
        ltv = vyse / zastava if zastava else 0
        if ltv > 0.7001:
            varovani.append(f"Úvěr ve výši {ltv:.0%} hodnoty (LTV) překračuje doporučení ČNB 70 % pro investiční hypotéky (od 1. 4. 2026) – ověřit u banky.")
        if u.get("sazba") is None:
            chyby.append("U úvěru chybí úroková sazba.")
        for k, d, txt in (("splatnost_let", 30, "30 let"), ("fixace_let", 5, "5 let")):
            if u.get(k) is None:
                u[k] = d
                vychozi.append({"pole": k.replace("_", " "), "hodnota": txt, "duvod": "nezadáno"})
        if u.get("sazba_po_fixaci") is None and u.get("sazba") is not None:
            u["sazba_po_fixaci"] = u["sazba"]
            vychozi.append({"pole": "sazba po fixaci", "hodnota": u["sazba"], "duvod": "nezadáno – stejná jako dnes; stres ji zvyšuje"})
    else:
        vyse, ltv = 0.0, 0.0
    poplatky_uver = sum(p.get("castka", 0) for p in (u.get("poplatky_jednorazove") or [])) if pouzit else 0

    d = dict(profil.get("dane") or {})
    if not profil.get("dane"):
        vychozi.append({"pole": "daně", "hodnota": "FO § 9, sazba 15 %, porovnání paušálu a skutečných výdajů",
                        "duvod": "nezadáno"})
    d.setdefault("rezim", "FO_par9")
    d.setdefault("metoda", "porovnat")
    d.setdefault("sazba", 0.15)
    if d["rezim"] != "FO_par9":
        varovani.append(f"Daňový režim {d['rezim']} není ve fázi 1 podporován – výpočet daně je jen orientační dle § 9 FO.")

    horizont = profil.get("horizont_let")
    if not horizont:
        horizont = 10
        vychozi.append({"pole": "horizont", "hodnota": "10 let", "duvod": "nezadáno"})

    prov = karta.get("provoz") or {}
    mesicni_provoz = (prov.get("svj_vlastnik_mesicne") or 0) + ((prov.get("pojisteni_rocne") or 0)
                     + (prov.get("dan_z_nemovitosti_rocne") or 0) + (prov.get("udrzba_rocne") or 0)
                     + (prov.get("ostatni_rocne") or 0)) / 12

    r = profil.get("rezerva") or {}
    if r.get("castka") is not None:
        rezerva = float(r["castka"])
    else:
        mes = r.get("mesicu", 3)
        splatka0 = anuita(vyse, (u.get("sazba") or 0) / 12, int(u.get("splatnost_let", 30) * 12)) if pouzit else 0
        rezerva = round(mes * (mesicni_provoz + splatka0), -3)
        if not profil.get("rezerva"):
            vychozi.append({"pole": "rezerva", "hodnota": rezerva, "duvod": "nezadáno – 3 měsíce provozu a splátek"})

    sprava = profil.get("sprava") or {}
    if not profil.get("sprava"):
        vychozi.append({"pole": "správa", "hodnota": "vlastní", "duvod": "nezadáno"})

    trh = karta.get("trh") or {}
    datum = profil.get("datum_nakupu")
    datum = dt.date.fromisoformat(datum) if datum else dt.date.today().replace(day=1)
    datum = datum.replace(day=1)

    overeno = karta.get("datum_overeni")
    if overeno:
        stari = (dt.date.today() - dt.date.fromisoformat(overeno)).days
        if stari > STARI_DAT_DNI:
            varovani.append(f"Tržní údaje karty jsou {stari} dní staré (ověřeno {overeno}) – doporučena aktualizace.")

    vstupy = {
        "karta": karta, "profil": profil, "varianta": var, "kupni_cena": float(cena or 0),
        "kapital": None if kapital is None else float(kapital),
        "transakce": sum(t.get("castka", 0) or 0 for t in (karta.get("transakcni_naklady") or [])),
        "uver": {"pouzit": pouzit, "vyse": vyse, "ltv": ltv, "sazba": u.get("sazba") or 0.0,
                 "sazba_po_fixaci": u.get("sazba_po_fixaci") or u.get("sazba") or 0.0,
                 "fixace_let": u.get("fixace_let", 5), "splatnost_let": u.get("splatnost_let", 30),
                 "poplatky_jednorazove": poplatky_uver, "poplatky_mesicne": u.get("poplatky_mesicne", 0) or 0},
        "dane": d, "horizont_let": int(horizont), "rezerva": rezerva, "sprava": sprava, "trh": trh,
        "provoz": prov, "datum": datum, "kriteria": profil.get("kriteria") or {},
        "diskont": profil.get("diskontni_sazba", 0.07), "obnova": karta.get("obnova") or [],
        "podil_pozemku": get_path(karta, "danove.podil_pozemku", 0.1),
        "prazdne_mesice": profil.get("prazdne_mesice"),
    }
    if "diskontni_sazba" not in profil:
        vychozi.append({"pole": "diskontní sazba", "hodnota": 0.07, "duvod": "nezadáno – pro NPV vlastního kapitálu"})
    return vstupy, vychozi, prepisy, chyby, varovani


# ---------------------------------------------------------------- simulace


def simuluj(v, sc=None, metoda=None, detail=True):
    """Měsíční model jednoho scénáře. sc = parametry scénáře. Vrací dict s toky a ukazateli."""
    sc = sc or VYCHOZI_STRES["zakladni"]
    ur = UROVNE[sc.get("uroven", "zakladni")]
    var, trh, prov, u = v["varianta"], v["trh"], v["provoz"], v["uver"]
    metoda = metoda or v["dane"]["metoda"]
    sazba_dane = v["dane"]["sazba"]

    cena = sc.get("kupni_cena", v["kupni_cena"])
    najem0 = sc.get("najem") or rozpeti(var.get("najem_mesicne"), ur[0]) or 0
    najem0 *= sc.get("najem_nasobek", 1.0)
    hodnota0 = sc.get("hodnota") or rozpeti(var.get("hodnota_po_dokonceni"), ur[1]) \
        or rozpeti(v["karta"].get("trzni_hodnota"), ur[1]) or cena
    hodnota0 *= sc.get("hodnota_nasobek", 1.0)
    g_najem = sc.get("rust_najmu", rozpeti(trh.get("rust_najmu_rocne"), ur[0]) or 0.0)
    g_cena = sc.get("rust_cen", rozpeti(trh.get("rust_cen_rocne"), ur[0]) or 0.0)
    neobs = sc.get("neobsazenost", rozpeti(trh.get("neobsazenost_mesicu_rocne"), ur[2]) or 0.0)
    neplac = sc.get("neplaceni", trh.get("neplaceni_podil", 0.0) or 0.0)
    infl = trh.get("inflace_nakladu_rocne", 0.0) or 0.0
    rek_plan = (var.get("rekonstrukce") or 0) * sc.get("rekonstrukce_planovany_nasobek", 1.0)
    rek = rek_plan * sc.get("rekonstrukce_nasobek", 1.0)
    vyb = var.get("vybaveni") or 0
    odst = int(var.get("odstavka_mesice") or 0)
    rek_danove = var.get("rekonstrukce_danove", "zhodnoceni")
    prodej_pct = trh.get("prodej_naklady_pct", 0.0363)
    prodej_fix = trh.get("prodej_naklady_fixni", 15000)
    stridani = trh.get("stridani_najemniku_let") or 3
    sprava_pct = v["sprava"].get("pct", 0.0) or 0.0
    najemnik_cena = v["sprava"].get("vyhledani_najemce", 0.0) or 0.0
    prazdny_naklad = prov.get("naklady_prazdny_byt_mesicne", 0) or 0

    H = int(sc.get("horizont_let", v["horizont_let"]))
    M = H * 12
    start = v["datum"]

    # úvěr
    vyse = u["vyse"] if "uver_vyse" not in sc else sc["uver_vyse"]
    if u["pouzit"] and "uver_vyse" not in sc and u.get("ltv") and "kupni_cena" in sc and not v["profil"].get("uver", {}).get("castka"):
        vyse = u["ltv"] * cena  # LTV se škáluje s cenou při hledání max. ceny
    sazba1 = sc.get("sazba", u["sazba"])
    sazba2 = sc.get("sazba_po_fixaci", u["sazba_po_fixaci"]) + sc.get("sazba_po_fixaci_plus", 0.0)
    if "sazba" in sc and "sazba_po_fixaci" not in sc:
        sazba2 = sazba1 + sc.get("sazba_po_fixaci_plus", 0.0)
    n_total = int(u["splatnost_let"] * 12)
    fix_m = int(u["fixace_let"] * 12)
    zustatek = vyse
    splatka = anuita(zustatek, sazba1 / 12, n_total)
    sazba_akt = sazba1

    # neplatič – měsíce bez inkasa (kombinovaný stres): první měsíce 2. roku nájmu
    bez_inkasa = set()
    if sc.get("mesice_bez_inkasa"):
        zac = odst + 13
        bez_inkasa = set(range(zac, zac + int(sc["mesice_bez_inkasa"])))
    prazdne = set(v["prazdne_mesice"] or []) if v.get("prazdne_mesice") else None

    # počáteční vklad
    transakce = v["transakce"]
    rozpocet = rek_plan + vyb
    rezerva_cil = v["rezerva"]
    vklad0 = cena + transakce + u["poplatky_jednorazove"] + rozpocet + rezerva_cil - vyse
    zustatek_hotovosti = vklad0 - (cena + transakce + u["poplatky_jednorazove"] - vyse)  # = rozpočet + rezerva

    tok_ek = [-vklad0]            # toky vlastního kapitálu (měsíc 0..M)
    tok_proj = [-(cena + transakce)]  # projekt bez úvěru, před daní
    radky = []
    rocni_dan_zaklad = {}
    dan_k_zaplaceni = {}  # kalendářní rok -> daň
    ztraty = []  # (rok, částka) převod ztráty max 5 let
    odpisy_celkem = 0.0
    odpis_zaklad = (cena + transakce) * (1 - v["podil_pozemku"])
    tz_pridano = 0.0
    tz_od_roku = None
    zaplacene_dane = 0.0
    vklady_dalsi = 0.0
    vyplaty = 0.0
    min_hotovost = zustatek_hotovosti
    rok_data = {}
    plan_utraceno = 0.0
    sum_jistina = 0.0
    sum_investice = 0.0
    sum_cf_po = 0.0
    najemnik_zacatky = set()
    if najemnik_cena:
        k = odst + 1
        while k <= M:
            najemnik_zacatky.add(k)
            k += int(stridani * 12)

    def rok_dict(Y):
        return rok_data.setdefault(Y, {"prijmy": 0.0, "provoz": 0.0, "uroky": 0.0, "poplatky": 0.0,
                                       "rekonstrukce_danova": 0.0, "obnova": 0.0, "mesicu": 0})

    for m in range(1, M + 1):
        datum = add_months(start, m - 1)
        Y = datum.year
        rok_drzeni = (m - 1) // 12 + 1
        rd = rok_dict(Y)
        rd["mesicu"] += 1
        f_infl = (1 + infl) ** (rok_drzeni - 1)

        # refixace
        if u["pouzit"] and m == fix_m + 1 and zustatek > 0:
            sazba_akt = sazba2
            splatka = anuita(zustatek, sazba_akt / 12, n_total - fix_m)

        # příjmy
        pronajato = m > odst
        potencial = najem0 * (1 + g_najem) ** ((max(m - odst, 1) - 1) // 12) if pronajato else 0.0
        if not pronajato:
            inkaso, faktor_prazdna = 0.0, 1.0
        elif prazdne is not None:
            inkaso = 0.0 if m in prazdne else potencial
            faktor_prazdna = 1.0 if m in prazdne else 0.0
        else:
            faktor_prazdna = min(max(neobs / 12, 0.0), 1.0)
            inkaso = potencial * (1 - faktor_prazdna)
        if m in bez_inkasa:
            inkaso = 0.0
        else:
            inkaso *= (1 - neplac)

        # provoz
        provoz = ((prov.get("svj_vlastnik_mesicne") or 0) + ((prov.get("pojisteni_rocne") or 0)
                  + (prov.get("dan_z_nemovitosti_rocne") or 0) + (prov.get("udrzba_rocne") or 0)
                  + (prov.get("ostatni_rocne") or 0)) / 12) * f_infl
        provoz += prazdny_naklad * f_infl * faktor_prazdna
        sprava = inkaso * sprava_pct
        najemnik = najemnik_cena * f_infl if m in najemnik_zacatky else 0.0
        noi = inkaso - provoz - sprava - najemnik

        # úvěr
        urok = zustatek * sazba_akt / 12 if zustatek > 0 else 0.0
        jistina = min(splatka - urok, zustatek) if zustatek > 0 else 0.0
        if zustatek > 0 and n_total and m == n_total:
            jistina = zustatek
        sluzba = (urok + jistina) if zustatek > 0 else 0.0
        zustatek -= jistina
        poplatek_m = u["poplatky_mesicne"] if zustatek > 0 or jistina > 0 else 0.0

        # investice
        rek_m = (rek / odst if odst else (rek if m == 1 else 0.0)) if m <= max(odst, 1) else 0.0
        vyb_m = vyb if m == max(odst, 1) else 0.0
        obn = sum(o.get("castka", 0) * f_infl for o in v["obnova"] if (o.get("rok") or 0) * 12 - 11 == m)
        if rek_danove == "zhodnoceni":
            tz_pridano += rek_m + vyb_m
            if m == max(odst, 1):
                tz_od_roku = Y + 1
        else:
            rd["rekonstrukce_danova"] += rek_m + vyb_m

        # daň zaplacená v dubnu za předchozí rok
        dan_platba = 0.0
        if datum.month == 4 and (Y - 1) in dan_k_zaplaceni:
            dan_platba = dan_k_zaplaceni.pop(Y - 1)

        cf_pred = noi - sluzba - poplatek_m - obn
        vstupni = rek_m + vyb_m
        cf_po = cf_pred - dan_platba
        sum_jistina += jistina
        sum_investice += rek_m + vyb_m
        sum_cf_po += cf_po
        zaplacene_dane += dan_platba

        rd["prijmy"] += inkaso
        rd["provoz"] += provoz + sprava + najemnik
        rd["uroky"] += urok
        rd["poplatky"] += poplatek_m + (u["poplatky_jednorazove"] if m == 1 else 0.0)
        rd["obnova"] += obn

        # konec kalendářního roku nebo konec držby -> daňový základ
        if datum.month == 12 or m == M:
            prijmy = rd["prijmy"]
            if Y == start.year:
                odpis = odpis_zaklad * 0.014
            else:
                odpis = odpis_zaklad * 0.034
            if tz_od_roku and Y >= tz_od_roku:
                odpis += tz_pridano * 0.034
            odpis = max(0.0, min(odpis, odpis_zaklad + tz_pridano - odpisy_celkem))
            skutecne = rd["provoz"] + rd["uroky"] + rd["poplatky"] + rd["obnova"] + rd["rekonstrukce_danova"] + odpis
            pausal = min(0.3 * prijmy, 600000.0)
            vydaje = pausal if metoda == "pausal" else skutecne
            if metoda != "pausal":
                odpisy_celkem += odpis
            zaklad = prijmy - vydaje
            if zaklad < 0:
                ztraty.append([Y, -zaklad])
                zaklad = 0.0
            else:
                for z in ztraty:
                    if Y - z[0] <= 5 and z[1] > 0 and zaklad > 0:
                        uz = min(z[1], zaklad)
                        z[1] -= uz
                        zaklad -= uz
            dan = max(zaklad, 0) * sazba_dane
            rocni_dan_zaklad[Y] = {"prijmy": prijmy, "vydaje": vydaje, "skutecne_vydaje": skutecne,
                                  "pausal": pausal, "odpisy": odpis if metoda != "pausal" else 0.0,
                                  "zaklad": zaklad, "dan": dan}
            if dan > 0:
                dan_k_zaplaceni[Y] = dan

        # hotovost investora: rezerva + nevyčerpaný rozpočet rekonstrukce
        plan_utraceno += ((rek_plan / odst) if odst else (rek_plan if m == 1 else 0.0)) if m <= max(odst, 1) else 0.0
        plan_utraceno += vyb if m == max(odst, 1) else 0.0
        zbyva_rozpocet = max(rozpocet - plan_utraceno, 0.0)
        cil = rezerva_cil + zbyva_rozpocet
        zustatek_hotovosti += cf_po - vstupni
        vklad = vyplata = 0.0
        if zustatek_hotovosti < 0:
            vklad = -zustatek_hotovosti
            zustatek_hotovosti = 0.0
        elif zustatek_hotovosti > cil and m < M:
            vyplata = zustatek_hotovosti - cil
            zustatek_hotovosti = cil
        min_hotovost = min(min_hotovost, zustatek_hotovosti)
        vklady_dalsi += vklad
        vyplaty += vyplata
        hodnota = hodnota0 * (1 + g_cena) ** (m / 12)

        tok = vyplata - vklad
        tok_p = noi - obn - rek_m - vyb_m

        prodej = None
        if m == M:
            cena_prodej = hodnota
            naklady_prodej = cena_prodej * prodej_pct + prodej_fix
            osvobozeno = H >= 10
            nabyvaci = cena + transakce + ((rek + vyb) if rek_danove == "zhodnoceni" else 0) - odpisy_celkem
            zisk = cena_prodej - naklady_prodej - nabyvaci
            dan_prodej = 0.0 if osvobozeno or zisk <= 0 else zisk * sazba_dane
            nezaplacene = sum(dan_k_zaplaceni.values())
            dan_k_zaplaceni.clear()
            ciste = cena_prodej - naklady_prodej - zustatek - dan_prodej - nezaplacene
            prodej = {"cena": cena_prodej, "naklady": naklady_prodej, "splaceni_uveru": zustatek,
                      "dan_z_prodeje": dan_prodej, "osvobozeno": osvobozeno, "zdanitelny_zisk": max(zisk, 0),
                      "dan_z_prijmu_nezaplacena": nezaplacene, "uvolnena_hotovost": zustatek_hotovosti,
                      "cisty_vynos": ciste + zustatek_hotovosti}
            zaplacene_dane += dan_prodej + nezaplacene
            tok += ciste + zustatek_hotovosti
            if ciste + zustatek_hotovosti < 0:
                vklady_dalsi += -(ciste + zustatek_hotovosti)
            else:
                vyplaty += ciste + zustatek_hotovosti
            tok_p += cena_prodej - naklady_prodej
        tok_ek.append(tok)
        tok_proj.append(tok_p)
        if detail or m <= 36:
            radky.append({"m": m, "datum": datum.isoformat(), "rok_drzeni": rok_drzeni, "najem_potencial": potencial,
                          "inkaso": inkaso, "neobsazeno_podil": faktor_prazdna, "najemnik": najemnik, "sprava": sprava,
                          "provoz": provoz + sprava + najemnik, "noi": noi, "urok": urok,
                          "jistina": jistina, "zustatek_uveru": zustatek, "obnova": obn, "vstupni_investice": vstupni,
                          "poplatky_uver": poplatek_m, "cf_pred_dani": cf_pred, "dan_platba": dan_platba,
                          "cf_po_dani": cf_po, "vklad": vklad, "vyplata": vyplata,
                          "hotovost_investora": zustatek_hotovosti, "hodnota": hodnota, "sazba": sazba_akt})

    # ---------------- ukazatele
    def rok_souhrn(rd_):
        return {k: sum(r[k] for r in rd_) for k in ("najem_potencial", "inkaso", "provoz", "noi", "urok", "jistina",
                                                    "obnova", "vstupni_investice", "poplatky_uver", "cf_pred_dani",
                                                    "dan_platba", "cf_po_dani", "vklad", "vyplata")}

    roky = []
    for r in range(1, H + 1):
        rr = [x for x in radky if x["rok_drzeni"] == r]
        if not rr:
            continue
        s = rok_souhrn(rr)
        s["rok"] = r
        s["zustatek_uveru"] = rr[-1]["zustatek_uveru"]
        s["hodnota"] = rr[-1]["hodnota"]
        s["hotovost_investora"] = rr[-1]["hotovost_investora"]
        s["ciste_jmeni"] = s["hodnota"] - s["zustatek_uveru"] + s["hotovost_investora"]
        roky.append(s)

    stab = (odst // 12) + 2 if odst > 0 else 1
    stab = min(stab, H)
    sr = next((x for x in roky if x["rok"] == stab), roky[0])
    r1 = roky[0]
    rocni_najem_plny = najem0 * 12
    naklady_celkem = cena + transakce + rek + vyb
    noi_stab = sr["noi"]
    dluh_stab = sr["urok"] + sr["jistina"]
    vklady_celkem = vklad0 + vklady_dalsi
    r_m, pozn = irr_mesicni(tok_ek)
    rp_m, pozn_p = irr_mesicni(tok_proj)
    diskont_m = (1 + v["diskont"]) ** (1 / 12) - 1
    # návratnost bez prodeje
    kum, navratnost = 0.0, None
    for x in radky:
        kum += x["vyplata"] - x["vklad"]
        if navratnost is None and kum >= vklad0 and x["m"] < M:
            navratnost = x["m"] / 12
    # kumulativní vázaný kapitál
    kum, peak = 0.0, 0.0
    for t, f in enumerate(tok_ek[:-1]):
        kum += -f
        peak = max(peak, kum)

    mesicni_vydaje_bez_najmu = (sr["provoz"] + sr["urok"] + sr["jistina"]) / 12
    ukazatele = {
        "vklad_pocatecni": vklad0,
        "vklad_bez_rezervy": vklad0 - rezerva_cil,
        "vklady_dalsi": vklady_dalsi,
        "vklady_celkem": vklady_celkem,
        "max_vazany_kapital": peak,
        "naklady_porizeni_bez_financovani": naklady_celkem,
        "uver": vyse, "ltv": (vyse / cena) if cena else 0,
        "splatka_pocatecni": anuita(vyse, sazba1 / 12, n_total),
        "hruby_vynos_z_ceny": rocni_najem_plny / cena if cena else None,
        "hruby_vynos_z_nakladu": rocni_najem_plny / naklady_celkem if naklady_celkem else None,
        "cisty_provozni_vynos": noi_stab / naklady_celkem if naklady_celkem else None,
        "stabilizovany_rok": stab,
        "noi_stab": noi_stab,
        "cf_pred_dani_rok1": r1["cf_pred_dani"], "cf_po_dani_rok1": r1["cf_po_dani"],
        "cf_pred_dani_stab": sr["cf_pred_dani"], "cf_po_dani_stab": sr["cf_po_dani"],
        "cf_mesicne_stab": sr["cf_pred_dani"] / 12,
        "cash_on_cash_stab": (sr["cf_po_dani"] / vklad0) if vklad0 > 0 else None,
        "dscr_stab": (noi_stab / dluh_stab) if dluh_stab > 0 else None,
        "xirr_ek": rocni(r_m), "xirr_poznamka": pozn,
        "irr_projekt_pred_dani": rocni(rp_m),
        "npv_ek": npv_m(diskont_m, tok_ek),
        "celkovy_zisk": vyplaty - vklady_celkem,
        "nasobek_kapitalu": (vyplaty / vklady_celkem) if vklady_celkem > 0 else None,
        "navratnost_bez_prodeje_let": navratnost,
        "zaplacene_dane": zaplacene_dane,
        "min_hotovost_investora": min_hotovost,
        "rezerva_pokryje_mesicu": (rezerva_cil / mesicni_vydaje_bez_najmu) if mesicni_vydaje_bez_najmu > 0 else None,
        "hodnota_na_konci": radky[-1]["hodnota"] if radky else None,
    }
    # rozklad celkového zisku: hotovostní provoz + splacená jistina + změna hodnoty po nákladech
    tu = (prodej or {}).get("dan_z_prijmu_nezaplacena", 0.0)
    provoz_hot = sum_cf_po - tu
    zisk_hodnota = ((prodej["cena"] - prodej["naklady"] - prodej["dan_z_prodeje"]) if prodej else 0.0) \
        - (cena + transakce + rek + vyb + u["poplatky_jednorazove"])
    rozklad = {"hotovostni_vysledek_provozu": provoz_hot, "splacena_jistina": sum_jistina,
               "zmena_hodnoty_po_nakladech": zisk_hodnota,
               "soucet": provoz_hot + sum_jistina + zisk_hodnota,
               "poznamka": "Hotovostní výsledek provozu je po úrocích a dani, bez splátek jistiny a bez vstupní "
                           "rekonstrukce; rekonstrukce, transakční a úvěrové poplatky jsou odečteny ve změně hodnoty."}

    return {"scenar": sc.get("nazev", "Scénář"), "parametry": {
                "kupni_cena": cena, "najem": najem0, "hodnota_po_dokonceni": hodnota0, "rust_najmu": g_najem,
                "rust_cen": g_cena, "neobsazenost_mesicu_rocne": neobs, "neplaceni": neplac,
                "rekonstrukce": rek, "vybaveni": vyb, "odstavka_mesice": odst, "sazba": sazba1,
                "sazba_po_fixaci": sazba2, "mesice_bez_inkasa": len(bez_inkasa), "horizont_let": H,
                "metoda_vydaju": metoda},
            "ukazatele": ukazatele, "prodej": prodej, "roky": roky, "dane_rocne": rocni_dan_zaklad,
            "rozklad": rozklad, "mesice": radky if detail else None, "toky_ek": tok_ek}


def simuluj_s_metodou(v, sc, detail=True):
    """Pro metodu 'porovnat' spočítá paušál i skutečné výdaje a vybere variantu s vyšším XIRR/NPV."""
    if v["dane"]["metoda"] != "porovnat":
        return simuluj(v, sc, detail=detail), None
    a = simuluj(v, sc, "pausal", detail)
    b = simuluj(v, sc, "skutecne", detail)
    ka, kb = a["ukazatele"]["npv_ek"], b["ukazatele"]["npv_ek"]
    vybrana = a if ka >= kb else b
    srovnani = {"pausal": {"dane": a["ukazatele"]["zaplacene_dane"], "npv": ka, "xirr": a["ukazatele"]["xirr_ek"]},
                "skutecne": {"dane": b["ukazatele"]["zaplacene_dane"], "npv": kb, "xirr": b["ukazatele"]["xirr_ek"]},
                "vybrano": "pausal" if vybrana is a else "skutecne"}
    return vybrana, srovnani


# ---------------------------------------------------------------- kritéria, mezní hodnoty, verdikt


def splnuje(v, vys):
    k, u = v["kriteria"], vys["ukazatele"]
    out = []
    if k.get("max_doplatek_mesicne") is not None:
        ok = u["cf_mesicne_stab"] >= -k["max_doplatek_mesicne"]
        out.append({"kriterium": "měsíční peněžní tok v ustáleném roce", "pozadavek": f"≥ −{k['max_doplatek_mesicne']:,.0f} Kč",
                    "hodnota": u["cf_mesicne_stab"], "splneno": ok})
    if k.get("min_xirr") is not None:
        x = u["xirr_ek"]
        out.append({"kriterium": "roční výnos vlastních peněz (XIRR)", "pozadavek": f"≥ {k['min_xirr']:.1%}",
                    "hodnota": x, "splneno": x is not None and x >= k["min_xirr"]})
    if k.get("min_dscr") is not None and u["dscr_stab"] is not None:
        out.append({"kriterium": "krytí splátek nájmem (DSCR)", "pozadavek": f"≥ {k['min_dscr']:.2f}", "hodnota": u["dscr_stab"],
                    "splneno": u["dscr_stab"] >= k["min_dscr"]})
    if k.get("min_cash_on_cash") is not None:
        c = u["cash_on_cash_stab"]
        out.append({"kriterium": "roční hotovostní výnos vkladu (cash-on-cash)", "pozadavek": f"≥ {k['min_cash_on_cash']:.1%}", "hodnota": c,
                    "splneno": c is not None and c >= k["min_cash_on_cash"]})
    if v["kapital"] is not None:
        potreba = u["vklad_pocatecni"]
        out.append({"kriterium": "počáteční vklad vs. kapitál", "pozadavek": f"≤ {v['kapital']:,.0f} Kč",
                    "hodnota": potreba, "splneno": potreba <= v["kapital"] + 1})
    return out


def mezni_hodnoty(v, zakl_sc):
    k = v["kriteria"]
    vys = {}
    metoda = None

    def run(**zmeny):
        sc = dict(zakl_sc)
        sc.update(zmeny)
        return simuluj(v, sc, metoda, detail=False)

    cena0 = v["kupni_cena"]

    def ok_vse(c):
        r = run(kupni_cena=c)
        return all(x["splneno"] for x in splnuje(v, r))

    if k or v["kapital"] is not None:
        lo, hi = cena0 * 0.4, cena0 * 1.6
        if ok_vse(lo):
            if ok_vse(hi):
                vys["max_kupni_cena"] = {"hodnota": hi, "poznamka": "kritéria splněna i při +60 % ceny"}
            else:
                for _ in range(40):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if ok_vse(mid) else (lo, mid)
                vys["max_kupni_cena"] = {"hodnota": round(lo, -4), "poznamka": "všechna kritéria investora včetně kapitálu"}
        else:
            vys["max_kupni_cena"] = {"hodnota": None, "poznamka": "kritéria nesplní ani cena o 60 % nižší – limituje jiný parametr"}

    def cf_stab(najem):
        return run(najem=najem)["ukazatele"]["cf_pred_dani_stab"]

    def cf_stab_po(najem):
        return run(najem=najem)["ukazatele"]["cf_po_dani_stab"]

    n0 = rozpeti(v["varianta"].get("najem_mesicne"), "zakladni") or 10000
    vys["najem_pro_nulove_cf_pred_dani"] = bisekce(cf_stab, 0, n0 * 4)
    vys["najem_pro_nulove_cf_po_dani"] = bisekce(cf_stab_po, 0, n0 * 4)

    if v["uver"]["pouzit"]:
        hranice = -(k.get("max_doplatek_mesicne") or 0) * 12

        def cf_sazba(s):
            return run(sazba=s, sazba_po_fixaci=s, sazba_po_fixaci_plus=0.0)["ukazatele"]["cf_pred_dani_stab"]
        vys["max_sazba"] = bisekce(cf_sazba, 0.0, 0.25, cil=hranice)
        vys["max_sazba_kriterium"] = "nulový peněžní tok" if not k.get("max_doplatek_mesicne") else f"doplatek nejvýše {k['max_doplatek_mesicne']:,.0f} Kč/měs."

    def xirr_hodnota(n):
        x = run(hodnota_nasobek=n)["ukazatele"]["xirr_ek"]
        return -1 if x is None else x
    zakl = run()
    cena_konec = zakl["prodej"]["cena"]
    n0x = bisekce(xirr_hodnota, 0.05, 3.0, cil=0.0)
    vys["min_prodejni_cena_navrat_vkladu"] = cena_konec * n0x if n0x else None
    if k.get("min_xirr") is not None:
        nc = bisekce(xirr_hodnota, 0.05, 4.0, cil=k["min_xirr"])
        vys["min_prodejni_cena_cilovy_vynos"] = cena_konec * nc if nc else None

    if (v["varianta"].get("rekonstrukce") or 0) > 0 and (k.get("min_xirr") is not None or k.get("max_doplatek_mesicne") is not None):
        r0 = v["varianta"]["rekonstrukce"]

        def ok_rek(nas):
            r = run(rekonstrukce_planovany_nasobek=nas)
            return all(x["splneno"] for x in splnuje(v, r) if x["kriterium"] != "počáteční vklad vs. kapitál")
        if ok_rek(0.0):
            lo, hi = 0.0, 5.0
            if ok_rek(hi):
                vys["max_rozpocet_rekonstrukce"] = r0 * hi
            else:
                for _ in range(40):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if ok_rek(mid) else (lo, mid)
                vys["max_rozpocet_rekonstrukce"] = round(r0 * lo, -3)
        else:
            vys["max_rozpocet_rekonstrukce"] = None
    if vys.get("max_kupni_cena", {}).get("hodnota") and v["karta"].get("inzerovana_cena"):
        vys["potrebna_sleva_z_inzeratu"] = max(0.0, 1 - vys["max_kupni_cena"]["hodnota"] / v["karta"]["inzerovana_cena"])
    return vys


def citlivost(v, zakl_sc):
    najem0 = rozpeti(v["varianta"].get("najem_mesicne"), "zakladni") or 0
    s0 = v["uver"]["sazba"]
    najmy = [najem0 * f for f in (0.85, 0.925, 1.0, 1.075, 1.15)]
    sazby = [max(0.0, s0 + d) for d in (-0.01, 0.0, 0.01, 0.02, 0.03)] if v["uver"]["pouzit"] else [0.0]
    t1 = []
    for n in najmy:
        row = []
        for s in sazby:
            sc = dict(zakl_sc, najem=n, sazba=s, sazba_po_fixaci=s)
            row.append(simuluj(v, sc, detail=False)["ukazatele"]["cf_mesicne_stab"])
        t1.append(row)
    ceny = [v["kupni_cena"] * f for f in (0.9, 0.95, 1.0, 1.05, 1.1)]
    hodnoty = [0.85, 0.925, 1.0, 1.075, 1.15]
    t2 = []
    for c in ceny:
        row = []
        for h in hodnoty:
            sc = dict(zakl_sc, kupni_cena=c, hodnota_nasobek=h)
            row.append(simuluj(v, sc, detail=False)["ukazatele"]["xirr_ek"])
        t2.append(row)
    return {"najem_x_sazba": {"radky_najem": najmy, "sloupce_sazba": sazby, "hodnota": "měsíční CF před daní, stabilizovaný rok", "data": t1},
            "cena_x_hodnota": {"radky_cena": ceny, "sloupce_hodnota_nasobek": hodnoty, "hodnota": "XIRR vlastního kapitálu", "data": t2}}


def verdikt(v, kriteria_zakl, kriteria_nepr, stres, chyby):
    if chyby:
        return "nedostatek dat", chyby
    if not v["kriteria"]:
        return "bez kritérií", ["Investor nezadal kritéria – výsledek je vyhodnocení, ne verdikt."]
    nesplnene = [k["kriterium"] for k in kriteria_zakl if not k["splneno"]]
    if nesplnene:
        return "neodpovídá", [f"V základním scénáři nesplněno: {', '.join(nesplnene)}."]
    duvody = []
    nepr = [k["kriterium"] for k in kriteria_nepr if not k["splneno"]]
    if nepr:
        duvody.append(f"V nepříznivém scénáři nesplněno: {', '.join(nepr)}.")
    if v["kapital"] is not None and stres["ukazatele"]["vklady_celkem"] > v["kapital"]:
        duvody.append(f"V kombinovaném stresu je potřeba celkem {stres['ukazatele']['vklady_celkem']:,.0f} Kč vkladů, víc než kapitál investora.")
    if duvody:
        return "odpovídá jen za podmínek", duvody
    return "odpovídá kritériím", ["Kritéria splněna v základním i nepříznivém scénáři a kombinovaný stres pokryje kapitál."]


def analyza(karta, profil, scenare=None):
    v, vychozi, prepisy, chyby, varovani = priprav(karta, profil)
    if v is None or any("kupní cena" in c for c in chyby):
        return {"chyby": chyby, "vychozi": vychozi, "prepisy": prepisy, "varovani": varovani}
    sc_def = copy.deepcopy(VYCHOZI_STRES)
    for k, val in (scenare or profil.get("scenare") or {}).items():
        sc_def.setdefault(k, {}).update(val)
    vysledky, srovnani_metod = {}, None
    metoda_zakl = None
    for k, sc in sc_def.items():
        if k == "zakladni":
            r, srovnani_metod = simuluj_s_metodou(v, sc, detail=True)
            metoda_zakl = r["parametry"]["metoda_vydaju"]
        else:
            r = simuluj(v, sc, metoda_zakl, detail=(k in ("nepriznivy", "kombinovany_stres")))
        vysledky[k] = r
    v2 = dict(v)
    v2["dane"] = dict(v["dane"], metoda=metoda_zakl)
    kz = splnuje(v2, vysledky["zakladni"])
    kn = splnuje(v2, vysledky["nepriznivy"])
    mezni = mezni_hodnoty(v2, sc_def["zakladni"])
    cit = citlivost(v2, sc_def["zakladni"])
    zaver, duvody = verdikt(v2, kz, kn, vysledky["kombinovany_stres"], [c for c in chyby if "kupní cena" not in c])
    podminky = []
    mk = mezni.get("max_kupni_cena", {}).get("hodnota")
    if mk and mk < v["kupni_cena"]:
        podminky.append(f"Kupní cena nejvýše {mk:,.0f} Kč (dnes uvažováno {v['kupni_cena']:,.0f} Kč).".replace(",", " "))
    elif mk:
        podminky.append(f"Kritéria platí do kupní ceny {mk:,.0f} Kč.".replace(",", " "))
    for ch in v["karta"].get("chybejici") or []:
        podminky.append(f"Ověřit před nákupem: {ch}")
    return {
        "meta": {"vytvoreno": dt.date.today().isoformat(), "nemovitost": v["karta"].get("nazev"),
                 "adresa": v["karta"].get("adresa"), "investor": profil.get("jmeno"),
                 "varianta": v["varianta"].get("nazev"), "karta_overena": v["karta"].get("datum_overeni"),
                 "metoda_vydaju": metoda_zakl, "datum_nakupu": v["datum"].isoformat()},
        "verdikt": {"zaver": zaver, "duvody": duvody, "podminky": podminky},
        "kriteria": {"zakladni": kz, "nepriznivy": kn},
        "scenare": vysledky, "mezni_hodnoty": mezni, "citlivost": cit,
        "srovnani_metod_vydaju": srovnani_metod,
        "vstupy": {"kupni_cena": v["kupni_cena"], "kapital": v["kapital"], "transakce": v["transakce"],
                   "transakcni_polozky": v["karta"].get("transakcni_naklady"),
                   "uver": v["uver"], "dane": v2["dane"], "horizont_let": v["horizont_let"],
                   "rezerva": v["rezerva"], "sprava": v["sprava"], "kriteria": v["kriteria"], "diskont": v["diskont"],
                   "provoz": v["provoz"], "obnova": v["obnova"], "trh": {k: val for k, val in v["trh"].items() if not k.startswith("srovnani")},
                   "srovnani_najem": v["trh"].get("srovnani_najem"), "srovnani_prodej": v["trh"].get("srovnani_prodej"),
                   "varianta": v["varianta"], "zdroje_karty": v["karta"].get("zdroje"),
                   "zdroje_profilu": profil.get("zdroje")},
        "vychozi": vychozi, "prepisy": prepisy, "varovani": varovani, "chyby": chyby,
    }


# ---------------------------------------------------------------- krok A


def ukazatele_karty(karta):
    out = {"nemovitost": karta.get("nazev"), "datum_overeni": karta.get("datum_overeni"), "varianty": [], "varovani": []}
    cena = karta.get("inzerovana_cena") or 0
    trans = sum(t.get("castka", 0) or 0 for t in (karta.get("transakcni_naklady") or []))
    prov = karta.get("provoz") or {}
    trh = karta.get("trh") or {}
    rocni_provoz = (prov.get("svj_vlastnik_mesicne") or 0) * 12 + (prov.get("pojisteni_rocne") or 0) \
        + (prov.get("dan_z_nemovitosti_rocne") or 0) + (prov.get("udrzba_rocne") or 0) + (prov.get("ostatni_rocne") or 0)
    for var in karta.get("varianty") or []:
        rad = {"id": var.get("id"), "nazev": var.get("nazev")}
        naklady = cena + trans + (var.get("rekonstrukce") or 0) + (var.get("vybaveni") or 0)
        rad["naklady_celkem"] = naklady
        for ur in ("nizky", "zakladni", "vysoky"):
            n = rozpeti(var.get("najem_mesicne"), ur) or 0
            neo = rozpeti(trh.get("neobsazenost_mesicu_rocne"), UROVNE[ur][2]) or 0
            efekt = n * (12 - neo) * (1 - (trh.get("neplaceni_podil") or 0))
            noi = efekt - rocni_provoz - (prov.get("naklady_prazdny_byt_mesicne") or 0) * neo
            rad[ur] = {"najem": n, "hruby_vynos_z_ceny": n * 12 / cena if cena else None,
                       "hruby_vynos_z_nakladu": n * 12 / naklady if naklady else None,
                       "noi": noi, "cisty_provozni_vynos": noi / naklady if naklady else None}
        out["varianty"].append(rad)
    pov = ["inzerovana_cena", "varianty", "provoz", "trh"]
    for p in pov:
        if not karta.get(p):
            out["varovani"].append(f"Karta nemá vyplněno pole '{p}'.")
    if karta.get("datum_overeni"):
        stari = (dt.date.today() - dt.date.fromisoformat(karta["datum_overeni"])).days
        if stari > STARI_DAT_DNI:
            out["varovani"].append(f"Tržní údaje jsou {stari} dní staré – nabídnout aktualizaci.")
    for t in ("srovnani_najem", "srovnani_prodej"):
        n = len(trh.get(t) or [])
        if n < 5:
            out["varovani"].append(f"{t}: jen {n} srovnání (cíl ≥ 5) – rozpětí je nejisté.")
    out["chybejici"] = karta.get("chybejici") or []
    return out


def _json_default(o):
    if isinstance(o, (dt.date,)):
        return o.isoformat()
    raise TypeError(str(type(o)))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("karta")
    a.add_argument("karta")
    a.add_argument("-o", "--out")
    b = sub.add_parser("analyza")
    b.add_argument("karta")
    b.add_argument("profil")
    b.add_argument("-o", "--out", required=True)
    b.add_argument("--scenare")
    args = ap.parse_args()
    if args.cmd == "karta":
        res = ukazatele_karty(nacti(args.karta))
    else:
        res = analyza(nacti(args.karta), nacti(args.profil), nacti(args.scenare) if args.scenare else None)
    txt = json.dumps(res, ensure_ascii=False, indent=1, default=_json_default)
    if getattr(args, "out", None):
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(txt)
        if args.cmd == "analyza":
            if res.get("chyby") and "scenare" not in res:
                print("CHYBY:", *res["chyby"], sep="\n - ")
                sys.exit(2)
            z = res["scenare"]["zakladni"]["ukazatele"]
            print(f"Verdikt: {res['verdikt']['zaver']}")
            print(f"Počáteční vklad {z['vklad_pocatecni']:,.0f} Kč | CF stab. {z['cf_mesicne_stab']:,.0f} Kč/měs | "
                  f"XIRR {z['xirr_ek'] if z['xirr_ek'] is None else round(z['xirr_ek']*100, 2)} %")
            for w in res["varovani"]:
                print("VAROVÁNÍ:", w)
            if res["chyby"]:
                print("CHYBĚJÍCÍ POVINNÉ:", *res["chyby"], sep="\n - ")
    else:
        print(txt)


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    main()
