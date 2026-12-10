#!/usr/bin/env python3
"""Kontrolní příklad ze zadání (oddíl 12) + kontroly konzistence. Spuštění: python test_kontrolni.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine  # noqa: E402

KARTA = {
    "nazev": "Kontrolní příklad", "inzerovana_cena": 4000000,
    "transakcni_naklady": [{"nazev": "nákupní náklady", "castka": 100000}],
    "varianty": [{"id": "z", "nazev": "Vstupní úpravy", "rekonstrukce": 300000, "vybaveni": 0,
                  "odstavka_mesice": 0, "najem_mesicne": 19000, "hodnota_po_dokonceni": 4400000,
                  "rekonstrukce_danove": "zhodnoceni"}],
    "provoz": {"udrzba_rocne": 40000},
    "trh": {"rust_najmu_rocne": 0, "rust_cen_rocne": 0, "neobsazenost_mesicu_rocne": 0,
            "neplaceni_podil": 0, "inflace_nakladu_rocne": 0, "prodej_naklady_pct": 0, "prodej_naklady_fixni": 0},
}
PROFIL = {
    "jmeno": "Test", "kapital": 2000000, "datum_nakupu": "2027-01-01",
    "uver": {"pouzit": True, "castka": 2800000, "sazba": 0.05, "splatnost_let": 30, "fixace_let": 30},
    "dane": {"metoda": "pausal", "sazba": 0.0}, "horizont_let": 10, "rezerva": {"castka": 100000},
    "prazdne_mesice": [12], "diskontni_sazba": 0.07,
}


def blizko(a, b, tol=0.02):
    return abs(a - b) <= tol


def main():
    v, *_ = engine.priprav(KARTA, PROFIL)
    r = engine.simuluj(v, engine.VYCHOZI_STRES["zakladni"], "pausal")
    u, r1 = r["ukazatele"], r["roky"][0]
    kontroly = [
        ("vklad bez rezervy", u["vklad_bez_rezervy"], 1600000.0),
        ("počáteční vklad", u["vklad_pocatecni"], 1700000.0),
        ("měsíční splátka", u["splatka_pocatecni"], 15031.01),
        ("roční dluhová služba", r1["urok"] + r1["jistina"], 180372.07),
        ("inkasované nájemné", r1["inkaso"], 209000.0),
        ("NOI", r1["noi"], 169000.0),
        ("CF před daní rok 1", r1["cf_pred_dani"], -11372.07),
        ("hrubý výnos z ceny", round(u["hruby_vynos_z_ceny"] * 100, 2), 5.70),
        ("hrubý výnos z nákladů", round(u["hruby_vynos_z_nakladu"] * 100, 2), 5.18),
        ("splacená jistina 12 m", r1["jistina"], 41310.23),
        ("zůstatek po 12 m", r1["zustatek_uveru"], 2758689.77),
    ]
    chyb = 0
    for nazev, a, b in kontroly:
        ok = blizko(a, b, 0.05)
        chyb += not ok
        print(f"{'OK ' if ok else 'ERR'} {nazev}: {a:,.2f} (očekáváno {b:,.2f})")
    # čistý provozní výnos z celkových nákladů při skutečné obsazenosti 11/12 = 169000/4.4M
    cpv = r1["noi"] / u["naklady_porizeni_bez_financovani"]
    print(f"{'OK ' if abs(cpv*100-3.84)<0.01 else 'ERR'} čistý provozní výnos rok 1: {cpv*100:.2f} %")

    # konzistence: rozklad = celkový zisk; dluh; nulový úvěr; nulová sazba
    rz = r["rozklad"]
    ok = blizko(rz["soucet"], u["celkovy_zisk"], 1.0)
    chyb += not ok
    print(f"{'OK ' if ok else 'ERR'} rozklad = celkový zisk: {rz['soucet']:,.0f} vs {u['celkovy_zisk']:,.0f}")
    for popis, uv in (("bez úvěru", {"pouzit": False}),
                      ("nulová sazba", {"pouzit": True, "castka": 2800000, "sazba": 0.0, "splatnost_let": 30, "fixace_let": 5})):
        p = dict(PROFIL, uver=uv)
        vv, *_ = engine.priprav(KARTA, p)
        rr = engine.simuluj(vv, engine.VYCHOZI_STRES["zakladni"], "pausal")
        ok = blizko(rr["rozklad"]["soucet"], rr["ukazatele"]["celkovy_zisk"], 1.0) and rr["ukazatele"]["xirr_ek"] is not None
        chyb += not ok
        print(f"{'OK ' if ok else 'ERR'} {popis}: XIRR {rr['ukazatele']['xirr_ek']:.4f}, DSCR {rr['ukazatele']['dscr_stab']}")
    # skutečné výdaje + prodej před 10 lety (daň z prodeje)
    p = dict(PROFIL, horizont_let=5, dane={"metoda": "porovnat", "sazba": 0.15})
    res = engine.analyza(KARTA, p)
    z = res["scenare"]["zakladni"]
    print(f"OK  analýza proběhla: verdikt {res['verdikt']['zaver']}, metoda {res['meta']['metoda_vydaju']}, "
          f"daň z prodeje {z['prodej']['dan_z_prodeje']:,.0f}, max cena {res['mezni_hodnoty'].get('max_kupni_cena')}")
    ok = blizko(z["rozklad"]["soucet"], z["ukazatele"]["celkovy_zisk"], 1.0)
    chyb += not ok
    print(f"{'OK ' if ok else 'ERR'} rozklad s daněmi: {z['rozklad']['soucet']:,.0f} vs {z['ukazatele']['celkovy_zisk']:,.0f}")
    print("\nVÝSLEDEK:", "vše v pořádku" if chyb == 0 else f"{chyb} chyb")
    sys.exit(1 if chyb else 0)


if __name__ == "__main__":
    main()
