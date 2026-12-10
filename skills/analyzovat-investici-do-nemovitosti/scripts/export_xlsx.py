#!/usr/bin/env python3
"""Upravitelný XLSX model základního scénáře se vzorci (měsíční model, roky, přehled) + hodnoty scénářů a daní.

Použití: python export_xlsx.py vysledky.json -o model.xlsx
Poté přepočítat, např. LibreOffice: soffice --headless --convert-to xlsx model.xlsx
"""
import sys
import argparse
import json

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

FONT = "Arial"
BLUE = Font(name=FONT, color="0000FF")
BOLD = Font(name=FONT, bold=True)
BASE = Font(name=FONT)
GREY = Font(name=FONT, color="6B7280", italic=True, size=9)
HEAD = Font(name=FONT, bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F4E79")
INFILL = PatternFill("solid", fgColor="EEF4FB")
VALFILL = PatternFill("solid", fgColor="F3F4F6")
THIN = Border(bottom=Side(style="thin", color="D1D5DB"))
KC = '#,##0 "Kč";[Red]-#,##0 "Kč"'
PCT = "0.00%"
NUM = "#,##0.00"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vysledky")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    r = json.load(open(a.vysledky, encoding="utf-8"))
    z = r["scenare"]["zakladni"]
    p, vs, uv = z["parametry"], r["vstupy"], r["vstupy"]["uver"]
    prov = vs["provoz"] or {}
    trh = vs["trh"] or {}
    mes = z["mesice"]
    M = len(mes)
    wb = Workbook()

    # ------------------------------------------------ Vstupy
    ws = wb.active
    ws.title = "Vstupy"
    ws["A1"] = "Vstupy základního scénáře"
    ws["A1"].font = Font(name=FONT, bold=True, size=14)
    ws["A2"] = "Modré buňky můžete měnit – měsíční model, roky a přehled se přepočítají. Daně a scénáře jsou hodnoty z výpočtu skriptu (list Daně, Scénáře)."
    ws["A2"].font = GREY
    radky = [
        ("cena", "Kupní cena", p["kupni_cena"], KC, "profil investora"),
        ("trans", "Transakční náklady", vs["transakce"], KC, "karta nemovitosti"),
        ("popl", "Jednorázové poplatky úvěru", uv["poplatky_jednorazove"], KC, "profil investora"),
        ("rek", "Rekonstrukce", p["rekonstrukce"], KC, "karta – zvolená varianta"),
        ("vyb", "Vybavení", p["vybaveni"], KC, "karta – zvolená varianta"),
        ("odst", "Odstávka před pronájmem (měsíce)", p["odstavka_mesice"], "0", "karta – zvolená varianta"),
        ("najem", "Výchozí nájem měsíčně bez služeb", p["najem"], KC, "karta – základní rozpětí"),
        ("gn", "Růst nájmu ročně", p["rust_najmu"], PCT, "karta – trh"),
        ("neobs", "Neobsazenost (měsíce za rok)", p["neobsazenost_mesicu_rocne"], NUM, "karta – trh"),
        ("neplac", "Neplacení nájmu (podíl)", p["neplaceni"], PCT, "karta – trh"),
        ("svj", "SVJ hrazené vlastníkem měsíčně", prov.get("svj_vlastnik_mesicne") or 0, KC, "karta – provoz"),
        ("poj", "Pojištění ročně", prov.get("pojisteni_rocne") or 0, KC, "karta – provoz"),
        ("dzn", "Daň z nemovitých věcí ročně", prov.get("dan_z_nemovitosti_rocne") or 0, KC, "karta – provoz"),
        ("udr", "Údržba ročně", prov.get("udrzba_rocne") or 0, KC, "karta – provoz"),
        ("ost", "Ostatní provoz ročně", prov.get("ostatni_rocne") or 0, KC, "karta – provoz"),
        ("prazdny", "Náklady prázdného bytu měsíčně", prov.get("naklady_prazdny_byt_mesicne") or 0, KC, "karta – provoz"),
        ("infl", "Inflace nákladů ročně", trh.get("inflace_nakladu_rocne") or 0, PCT, "karta – trh"),
        ("sprava", "Správa (podíl z inkasa)", (vs["sprava"] or {}).get("pct", 0) or 0, PCT, "profil investora"),
        ("uver", "Výše úvěru", uv["vyse"], KC, "profil investora"),
        ("s1", "Sazba do konce fixace", p["sazba"], PCT, "profil investora"),
        ("s2", "Sazba po fixaci", p["sazba_po_fixaci"], PCT, "profil investora / scénář"),
        ("fix", "Fixace (měsíce)", int(uv["fixace_let"] * 12), "0", "profil investora"),
        ("n", "Splatnost (měsíce)", int(uv["splatnost_let"] * 12), "0", "profil investora"),
        ("poplm", "Měsíční poplatky úvěru", uv.get("poplatky_mesicne") or 0, KC, "profil investora"),
        ("rez", "Vlastní rezerva (cílová)", vs["rezerva"], KC, "profil investora"),
        ("hod", "Hodnota po dokončení (dnešní ceny)", p["hodnota_po_dokonceni"], KC, "karta – základní rozpětí"),
        ("gc", "Růst cen ročně", p["rust_cen"], PCT, "karta – trh"),
        ("H", "Horizont (měsíce)", M, "0", "profil investora"),
        ("ppct", "Prodejní náklady (podíl)", trh.get("prodej_naklady_pct", 0.0363), PCT, "karta – trh"),
        ("pfix", "Prodejní náklady fixní", trh.get("prodej_naklady_fixni", 15000), KC, "karta – trh"),
        ("dprod", "Daň z prodeje (z výpočtu skriptu)", z["prodej"]["dan_z_prodeje"], KC, "výpočet skriptu – nepřepočítává se"),
        ("dnez", "Nezaplacená daň z nájmu při prodeji (skript)", z["prodej"]["dan_z_prijmu_nezaplacena"], KC, "výpočet skriptu – nepřepočítává se"),
    ]
    ref = {}
    ws.append([])
    ws.append(["Parametr", "Hodnota", "Zdroj"])
    for c in ws[4]:
        c.font, c.fill = HEAD, HFILL
    for key, label, val, fmt, zdroj in radky:
        ws.append([label, val, zdroj])
        row = ws.max_row
        ref[key] = f"Vstupy!$B${row}"
        ws.cell(row, 1).font = BASE
        b = ws.cell(row, 2)
        b.number_format = fmt
        if "skriptu" in zdroj:
            b.font, b.fill = BASE, VALFILL
        else:
            b.font, b.fill = BLUE, INFILL
        ws.cell(row, 3).font = GREY
    ws.column_dimensions["A"].width = 44
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 38

    # ------------------------------------------------ Měsíční model
    mm = wb.create_sheet("Měsíční model")
    hl = ["Měsíc", "Datum", "Rok držení", "Nájem potenciál", "Neobsazenost (podíl)", "Inkaso", "Provoz vč. správy",
          "Výměna nájemníka", "Čistý příjem (NOI)", "Sazba", "Splátka", "Úrok", "Jistina", "Zůstatek úvěru", "Obnova",
          "Tok před daní", "Daň (skript)", "Tok po dani", "Vstupní investice", "Cílová hotovost", "Hotovost investora",
          "Vklad", "Výplata", "Hodnota", "Tok vlastního kapitálu"]
    mm.append(["Měsíční model – základní scénář. Šedé sloupce jsou hodnoty ze skriptu (výměna nájemníka, obnova, daň)."])
    mm["A1"].font = GREY
    mm.append(hl)
    for c in mm[2]:
        c.font, c.fill = HEAD, HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    R = ref
    # řádek 3 = měsíc 0
    r0 = 3
    mm.cell(r0, 1, 0)
    mm.cell(r0, 2, "nákup")
    mm.cell(r0, 14, f"={R['uver']}")
    mm.cell(r0, 21, f"={R['rez']}+{R['rek']}+{R['vyb']}")
    mm.cell(r0, 25, f"=-({R['cena']}+{R['trans']}+{R['popl']}+{R['rek']}+{R['vyb']}+{R['rez']}-{R['uver']})")
    prazdne_explicitni = any(x["neobsazeno_podil"] in (0.0, 1.0) for x in mes if x["m"] > p["odstavka_mesice"]) and \
        all(x["neobsazeno_podil"] in (0.0, 1.0) for x in mes)
    for i, x in enumerate(mes):
        rr = r0 + 1 + i
        pr = rr - 1
        m = x["m"]
        mm.cell(rr, 1, m)
        mm.cell(rr, 2, x["datum"])
        mm.cell(rr, 3, f"=INT((A{rr}-1)/12)+1")
        mm.cell(rr, 4, f"=IF(A{rr}>{R['odst']},{R['najem']}*(1+{R['gn']})^INT((A{rr}-{R['odst']}-1)/12),0)")
        if prazdne_explicitni:
            mm.cell(rr, 5, x["neobsazeno_podil"])
        else:
            mm.cell(rr, 5, f"=IF(A{rr}<={R['odst']},1,MIN(MAX({R['neobs']}/12,0),1))")
        mm.cell(rr, 6, f"=D{rr}*(1-E{rr})*(1-{R['neplac']})")
        mm.cell(rr, 7, f"=({R['svj']}+({R['poj']}+{R['dzn']}+{R['udr']}+{R['ost']})/12)*(1+{R['infl']})^(C{rr}-1)"
                        f"+{R['prazdny']}*(1+{R['infl']})^(C{rr}-1)*E{rr}+F{rr}*{R['sprava']}")
        mm.cell(rr, 8, x["najemnik"])
        mm.cell(rr, 9, f"=F{rr}-G{rr}-H{rr}")
        mm.cell(rr, 10, f"=IF(A{rr}<={R['fix']},{R['s1']},{R['s2']})")
        if i == 0:
            mm.cell(rr, 11, f"=IF(N{pr}<=0,0,PMT(J{rr}/12,{R['n']},-N{pr}))")
        else:
            mm.cell(rr, 11, f"=IF(N{pr}<=0,0,IF(A{rr}={R['fix']}+1,PMT(J{rr}/12,{R['n']}-{R['fix']},-N{pr}),K{pr}))")
        mm.cell(rr, 12, f"=IF(N{pr}>0,N{pr}*J{rr}/12,0)")
        mm.cell(rr, 13, f"=IF(N{pr}>0,IF(A{rr}={R['n']},N{pr},MIN(K{rr}-L{rr},N{pr})),0)")
        mm.cell(rr, 14, f"=N{pr}-M{rr}")
        mm.cell(rr, 15, x["obnova"])
        mm.cell(rr, 16, f"=I{rr}-L{rr}-M{rr}-IF(OR(N{pr}>0,M{rr}>0),{R['poplm']},0)-O{rr}")
        mm.cell(rr, 17, x["dan_platba"])
        mm.cell(rr, 18, f"=P{rr}-Q{rr}")
        mm.cell(rr, 19, f"=IF({R['odst']}=0,IF(A{rr}=1,{R['rek']}+{R['vyb']},0),IF(A{rr}<={R['odst']},{R['rek']}/{R['odst']},0)+IF(A{rr}={R['odst']},{R['vyb']},0))")
        mm.cell(rr, 20, f"={R['rez']}+MAX({R['rek']}+{R['vyb']}-SUM($S${r0+1}:S{rr}),0)")
        mm.cell(rr, 22, f"=MAX(-(U{pr}+R{rr}-S{rr}),0)")
        mm.cell(rr, 23, f"=IF(A{rr}<{R['H']},MAX(U{pr}+R{rr}-S{rr}-T{rr},0),0)")
        mm.cell(rr, 21, f"=U{pr}+R{rr}-S{rr}+V{rr}-W{rr}")
        mm.cell(rr, 24, f"={R['hod']}*(1+{R['gc']})^(A{rr}/12)")
        if m == M:
            mm.cell(rr, 25, f"=W{rr}-V{rr}+Přehled!$B$20")
        else:
            mm.cell(rr, 25, f"=W{rr}-V{rr}")
        for col in (8, 15, 17):
            mm.cell(rr, col).fill = VALFILL
    last = r0 + M
    fmts = {4: KC, 5: "0.00", 6: KC, 7: KC, 8: KC, 9: KC, 10: PCT, 11: KC, 12: KC, 13: KC, 14: KC, 15: KC, 16: KC,
            17: KC, 18: KC, 19: KC, 20: KC, 21: KC, 22: KC, 23: KC, 24: KC, 25: KC}
    for row in mm.iter_rows(min_row=r0, max_row=last):
        for c in row:
            c.font = BASE
            if c.column in fmts:
                c.number_format = fmts[c.column]
    for col in range(1, len(hl) + 1):
        mm.column_dimensions[get_column_letter(col)].width = 13 if col > 2 else 9
    mm.freeze_panes = "D3"
    mm.row_dimensions[2].height = 42

    # ------------------------------------------------ Roky
    ry = wb.create_sheet("Roky")
    hl2 = ["Rok držení", "Inkaso", "Provoz + nájemník", "Čistý příjem (NOI)", "Úrok", "Jistina", "Obnova", "Vstupní investice",
           "Tok před daní", "Daň", "Tok po dani", "Zůstatek úvěru", "Hodnota", "Hotovost investora", "Čisté jmění"]
    ry.append(hl2)
    for c in ry[1]:
        c.font, c.fill = HEAD, HFILL
        c.alignment = Alignment(wrap_text=True)
    rng = lambda col: f"'Měsíční model'!${col}${r0+1}:${col}${last}"  # noqa: E731
    H = M // 12
    for y in range(1, H + 1):
        rr = y + 1
        endrow = r0 + 12 * y
        ry.cell(rr, 1, y)
        for c, col in ((2, "F"), (5, "L"), (6, "M"), (7, "O"), (8, "S"), (9, "P"), (10, "Q"), (11, "R")):
            ry.cell(rr, c, f"=SUMIF({rng('C')},$A{rr},{rng(col)})")
        ry.cell(rr, 3, f"=SUMIF({rng('C')},$A{rr},{rng('G')})+SUMIF({rng('C')},$A{rr},{rng('H')})")
        ry.cell(rr, 4, f"=SUMIF({rng('C')},$A{rr},{rng('I')})")
        ry.cell(rr, 12, f"='Měsíční model'!N{endrow}")
        ry.cell(rr, 13, f"='Měsíční model'!X{endrow}")
        ry.cell(rr, 14, f"='Měsíční model'!U{endrow}")
        ry.cell(rr, 15, f"=M{rr}-L{rr}+N{rr}")
        for c in range(2, 16):
            ry.cell(rr, c).number_format = KC
            ry.cell(rr, c).font = BASE
    for col in range(1, 16):
        ry.column_dimensions[get_column_letter(col)].width = 15
    ry.row_dimensions[1].height = 32

    # ------------------------------------------------ Přehled
    ph = wb.create_sheet("Přehled", 0)
    u = z["ukazatele"]
    stab = u["stabilizovany_rok"]
    ph["A1"] = f"{r['meta']['nemovitost']} – {r['meta'].get('investor') or ''}"
    ph["A1"].font = Font(name=FONT, bold=True, size=14)
    ph["A2"] = f"Verdikt (skript): {r['verdikt']['zaver']} · varianta: {r['meta']['varianta']} · analýza {r['meta']['vytvoreno']}"
    ph["A2"].font = GREY
    ph.append([])
    ph.append(["Ukazatel", "Vzorec (přepočítává se)", "Skript", "Pozn."])
    for c in ph[4]:
        c.font, c.fill = HEAD, HFILL
    lr = f"'Měsíční model'!$Y${r0}:$Y${last}"
    lastrow = last
    rows = [
        ("Počáteční vlastní vklad", f"=-'Měsíční model'!Y{r0}", u["vklad_pocatecni"], KC, ""),
        ("Náklady pořízení bez financování", f"={R['cena']}+{R['trans']}+{R['rek']}+{R['vyb']}", u["naklady_porizeni_bez_financovani"], KC, ""),
        ("Hrubý výnos z kupní ceny", f"={R['najem']}*12/{R['cena']}", u["hruby_vynos_z_ceny"], PCT, ""),
        ("Hrubý výnos z celkových nákladů", f"={R['najem']}*12/B6", u["hruby_vynos_z_nakladu"], PCT, ""),
        ("Čistý příjem NOI (nájem po nákladech) – ustálený rok", f"=Roky!D{stab+1}", u["noi_stab"], KC, f"{stab}. rok držení"),
        ("Čistý provozní výnos", "=B9/B6", u["cisty_provozni_vynos"], PCT, ""),
        ("Peněžní tok před daní – ustálený rok", f"=Roky!I{stab+1}", u["cf_pred_dani_stab"], KC, ""),
        ("Peněžní tok před daní – měsíčně", "=B11/12", u["cf_mesicne_stab"], KC, ""),
        ("Peněžní tok po dani – ustálený rok", f"=Roky!K{stab+1}", u["cf_po_dani_stab"], KC, ""),
        ("Krytí splátek nájmem (DSCR)", f"=IF(Roky!E{stab+1}+Roky!F{stab+1}>0,B9/(Roky!E{stab+1}+Roky!F{stab+1}),\"bez dluhu\")", u["dscr_stab"], NUM, ""),
        ("Prodejní cena", f"='Měsíční model'!X{lastrow}", z["prodej"]["cena"], KC, ""),
        ("Prodejní náklady", f"=B15*{R['ppct']}+{R['pfix']}", z["prodej"]["naklady"], KC, ""),
        ("Splacení úvěru", f"='Měsíční model'!N{lastrow}", z["prodej"]["splaceni_uveru"], KC, ""),
        ("Daň z prodeje + nezaplacená daň", f"={R['dprod']}+{R['dnez']}", z["prodej"]["dan_z_prodeje"] + z["prodej"]["dan_z_prijmu_nezaplacena"], KC, "hodnota ze skriptu"),
        ("Uvolněná hotovost investora", f"='Měsíční model'!U{lastrow}", z["prodej"]["uvolnena_hotovost"], KC, ""),
        ("Čistě při prodeji", "=B15-B16-B17-B18+B19", z["prodej"]["cisty_vynos"], KC, ""),
        ("Roční výnos vlastních peněz (XIRR)", f"=(1+IRR({lr},0.005))^12-1", u["xirr_ek"], PCT, "vnitřní výnosové procento (IRR) měsíčních toků, převedené na rok"),
        ("Celkový zisk", f"=SUM({lr})", u["celkovy_zisk"], KC, "výplaty − vklady"),
        ("Další vklady v průběhu", f"=SUM('Měsíční model'!V{r0+1}:V{last})", u["vklady_dalsi"], KC, ""),
    ]
    for lab, f, sk, fmt, pz in rows:
        ph.append([lab, f, sk, pz])
        rr = ph.max_row
        ph.cell(rr, 2).number_format = fmt
        ph.cell(rr, 3).number_format = fmt
        ph.cell(rr, 2).font = BOLD
        ph.cell(rr, 3).font = GREY
        ph.cell(rr, 1).font = BASE
        ph.cell(rr, 4).font = GREY
    assert ph.cell(20, 1).value == "Čistě při prodeji", ph.cell(20, 1).value
    ph.cell(2, 1).comment = Comment("Sloupec Skript = hodnota z výpočetního jádra v době analýzy. Po úpravě vstupů se mění jen sloupec Vzorec; daně a scénáře přepočítá skript.", "analýza")
    ph.column_dimensions["A"].width = 38
    ph.column_dimensions["B"].width = 20
    ph.column_dimensions["C"].width = 20
    ph.column_dimensions["D"].width = 30

    # ------------------------------------------------ Scénáře (hodnoty)
    sc = wb.create_sheet("Scénáře")
    klice = list(r["scenare"].keys())
    sc.append(["Ukazatel (hodnoty ze skriptu)"] + [r["scenare"][k]["scenar"] for k in klice])
    for c in sc[1]:
        c.font, c.fill = HEAD, HFILL
    met = [("Nájem", lambda s: s["parametry"]["najem"], KC), ("Neobsazenost (měs./rok)", lambda s: s["parametry"]["neobsazenost_mesicu_rocne"], NUM),
           ("Sazba po fixaci", lambda s: s["parametry"]["sazba_po_fixaci"], PCT), ("Rekonstrukce", lambda s: s["parametry"]["rekonstrukce"], KC),
           ("Růst cen", lambda s: s["parametry"]["rust_cen"], PCT), ("Měsíčně přebytek / doplatek", lambda s: s["ukazatele"]["cf_mesicne_stab"], KC),
           ("Krytí splátek nájmem (DSCR)", lambda s: s["ukazatele"]["dscr_stab"], NUM), ("Vklady celkem", lambda s: s["ukazatele"]["vklady_celkem"], KC),
           ("Prodejní cena", lambda s: s["prodej"]["cena"], KC), ("Výnos vlastních peněz (XIRR)", lambda s: s["ukazatele"]["xirr_ek"], PCT),
           ("Celkový zisk", lambda s: s["ukazatele"]["celkovy_zisk"], KC)]
    for lab, f, fmt in met:
        sc.append([lab] + [f(r["scenare"][k]) for k in klice])
        for c in sc[sc.max_row][1:]:
            c.number_format = fmt
            c.font = BASE
    sc.column_dimensions["A"].width = 30
    for i in range(2, len(klice) + 2):
        sc.column_dimensions[get_column_letter(i)].width = 18

    # ------------------------------------------------ Daně (hodnoty)
    dn = wb.create_sheet("Daně")
    dn.append(["Kalendářní rok", "Příjmy", "Výdaje", "z toho odpisy", "Základ", "Daň"])
    for c in dn[1]:
        c.font, c.fill = HEAD, HFILL
    for y, d in sorted(z["dane_rocne"].items(), key=lambda t: int(t[0])):
        dn.append([int(y), d["prijmy"], d["vydaje"], d["odpisy"], d["zaklad"], d["dan"]])
        for c in dn[dn.max_row][1:]:
            c.number_format = KC
    dn.append([])
    dn.append([f"Metoda výdajů: {r['meta']['metoda_vydaju']}; sazba {r['vstupy']['dane']['sazba']:.0%}. Orientační výpočet skriptu – ověřit s daňovým poradcem."])
    dn.cell(dn.max_row, 1).font = GREY
    for col in "ABCDEF":
        dn.column_dimensions[col].width = 16

    # ------------------------------------------------ Předpoklady a zdroje
    zs = wb.create_sheet("Zdroje")
    zs.append(["Předpoklady, výchozí hodnoty a zdroje"])
    zs["A1"].font = BOLD
    for x in r.get("vychozi") or []:
        zs.append(["Výchozí hodnota", x["pole"], str(x["hodnota"]), x["duvod"]])
    for x in r.get("prepisy") or []:
        zs.append(["Přepis karty", x["pole"], str(x["z_karty"]), str(x["pro_analyzu"])])
    for w in r.get("varovani") or []:
        zs.append(["Varování", w])
    for zz in (vs.get("zdroje_karty") or []) + (vs.get("zdroje_profilu") or []):
        zs.append(["Zdroj", zz.get("popis"), zz.get("url", ""), zz.get("datum", "")])
    zs.column_dimensions["A"].width = 18
    zs.column_dimensions["B"].width = 60
    zs.column_dimensions["C"].width = 30
    zs.column_dimensions["D"].width = 40

    wb.save(a.out)
    print("XLSX:", a.out)


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    main()
