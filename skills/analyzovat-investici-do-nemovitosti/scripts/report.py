#!/usr/bin/env python3
"""Zpracovaná investiční analýza (HTML + PDF) z výsledků engine.py.

Použití:
  python report.py vysledky.json -o analyza.html [--pdf analyza.pdf] [--znacka "Název firmy"] [--barva "#1F4E79"]
  python report.py vysledky.json --karta karta-ukazatele.json ...   (volitelně)

PDF dělá sdílený skills/zacit/scripts/pdf.py (Playwright, Chrome v systému nebo WeasyPrint).
"""
import sys
import argparse
import base64
import html
import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25})

POS, NEG, NEU, MUTED = "#2E7D5B", "#C0392B", "#1F4E79", "#8A94A6"

# ---------------------------------------------------------------- formátování


def kc(x, des=0):
    if x is None:
        return "—"
    if abs(x) < 0.5:
        x = 0.0
    s = f"{x:,.{des}f}".replace(",", " ").replace(".", ",")
    return f"{s} Kč"


def tis(x):
    return "—" if x is None else f"{x/1000:,.0f}".replace(",", " ") + " tis."


def pct(x, des=1):
    if x is None:
        return "—"
    return f"{x*100:.{des}f} %".replace(".", ",")


def num(x, des=2):
    return "—" if x is None else f"{x:.{des}f}".replace(".", ",")


def rozp(o, procenta=True):
    """Rozpětí {nizky, zakladni, vysoky} jako text 'nízký / základ / vysoký'."""
    if o is None:
        return "—"
    f = (lambda x: pct(x, 1)) if procenta else (lambda x: num(x, 2))
    if isinstance(o, (int, float)):
        return f(o)
    vals = [o.get(k, o.get(k[:-1] + "a")) for k in ("nizky", "zakladni", "vysoky")]
    return " / ".join(f(v) if v is not None else "—" for v in vals)


def hodnota_txt(v):
    if isinstance(v, float) and abs(v) < 1:
        return pct(v, 2)
    if isinstance(v, (int, float)):
        return kc(v)
    return str(v)


def esc(s):
    return html.escape(str(s)) if s is not None else ""


def fig_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


fmt_tis = FuncFormatter(lambda v, _: f"{v/1000:,.0f}".replace(",", " "))
fmt_mil = FuncFormatter(lambda v, _: f"{v/1e6:.1f}".replace(".", ","))

# ---------------------------------------------------------------- grafy


def graf_cf(z, barva):
    roky = z["roky"]
    x = [r["rok"] for r in roky]
    cf = [r["cf_po_dani"] for r in roky]
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.bar(x, cf, color=[POS if c >= 0 else NEG for c in cf], width=0.65, label="Peněžní tok po dani")
    kum, k = [], 0
    for r in roky:
        k += r["cf_po_dani"]
        kum.append(k)
    ax.plot(x, kum, color=barva, marker="o", ms=3, lw=1.6, label="Kumulativně")
    ax.axhline(0, color="#333", lw=0.6)
    ax.yaxis.set_major_formatter(fmt_tis)
    ax.set_ylabel("tis. Kč")
    ax.set_xlabel("rok držení")
    ax.set_xticks(x)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.set_title("Roční peněžní tok po dani (bez vstupní rekonstrukce a bez prodeje)", fontsize=9, loc="left")
    return fig_b64(fig)


def graf_majetek(z, barva):
    roky = z["roky"]
    x = [0] + [r["rok"] for r in roky]
    hodnota = [z["parametry"]["hodnota_po_dokonceni"]] + [r["hodnota"] for r in roky]
    dluh = [z["ukazatele"]["uver"]] + [r["zustatek_uveru"] for r in roky]
    jmeni = [h - d for h, d in zip(hodnota, dluh)]
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.plot(x, hodnota, color=barva, lw=2, label="Odhad hodnoty")
    ax.plot(x, dluh, color=NEG, lw=2, label="Zůstatek úvěru")
    ax.fill_between(x, dluh, hodnota, color=barva, alpha=0.10)
    ax.plot(x, jmeni, color=POS, lw=2, ls="--", label="Vlastní podíl (hodnota − dluh)")
    ax.yaxis.set_major_formatter(fmt_mil)
    ax.set_ylabel("mil. Kč")
    ax.set_xlabel("rok držení")
    ax.set_xticks(x)
    ax.legend(frameon=False, fontsize=8, loc="center left")
    ax.set_title("Hodnota, dluh a vlastní podíl (základní scénář)", fontsize=9, loc="left")
    return fig_b64(fig)


def graf_rozklad(z, barva):
    r = z["rozklad"]
    polozky = [("Provoz (hotovost po úrocích a dani)", r["hotovostni_vysledek_provozu"]),
               ("Splacená jistina", r["splacena_jistina"]),
               ("Změna hodnoty po všech nákladech", r["zmena_hodnoty_po_nakladech"]),
               ("Celkový zisk", r["soucet"])]
    fig, ax = plt.subplots(figsize=(7.2, 2.2))
    y = list(range(len(polozky)))[::-1]
    vals = [p[1] for p in polozky]
    cols = [POS if v >= 0 else NEG for v in vals[:-1]] + [barva]
    ax.barh(y, vals, color=cols, height=0.6)
    ax.set_yticks(y)
    ax.set_yticklabels([p[0] for p in polozky])
    ax.axvline(0, color="#333", lw=0.6)
    ax.xaxis.set_major_formatter(fmt_tis)
    ax.set_xlabel("tis. Kč za celou dobu držení")
    for yi, v in zip(y, vals):
        ax.text(v, yi, "  " + tis(v) + "  ", va="center", ha="left" if v >= 0 else "right", fontsize=8)
    ax.grid(axis="y", visible=False)
    lo, hi = min(vals + [0]), max(vals + [0])
    pad = (hi - lo) * 0.25 or 1
    ax.set_xlim(lo - pad * (1 if lo < 0 else 0.1), hi + pad)
    ax.set_title("Z čeho vzniká výsledek", fontsize=9, loc="left")
    return fig_b64(fig)


def graf_scenare(scen, barva):
    klice = list(scen.keys())
    nazvy = [scen[k]["scenar"] for k in klice]
    xirr = [(scen[k]["ukazatele"]["xirr_ek"] or 0) * 100 for k in klice]
    cf = [scen[k]["ukazatele"]["cf_mesicne_stab"] for k in klice]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6))
    axs[0].bar(nazvy, xirr, color=[POS if v >= 0 else NEG for v in xirr])
    axs[0].set_title("Roční výnos vlastních peněz – XIRR (%)", fontsize=9, loc="left")
    axs[1].bar(nazvy, cf, color=[POS if v >= 0 else NEG for v in cf])
    axs[1].set_title("Měsíční peněžní tok před daní, ustálený rok (Kč)", fontsize=9, loc="left")
    for ax in axs:
        ax.axhline(0, color="#333", lw=0.6)
        ax.tick_params(axis="x", labelrotation=30, labelsize=7.5)
        for lab in ax.get_xticklabels():
            lab.set_ha("right")
    fig.tight_layout()
    return fig_b64(fig)


# ---------------------------------------------------------------- HTML části


def tabulka(hlavicka, radky, tridy=None, cls="t"):
    th = "".join(f"<th>{esc(h)}</th>" for h in hlavicka)
    tr = []
    for i, r in enumerate(radky):
        c = f' class="{tridy[i]}"' if tridy and tridy[i] else ""
        tr.append(f"<tr{c}>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>")
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(tr)}</tbody></table>'


def heat(v, lo, hi, kladne_dobre=True):
    if v is None:
        return "#eee"
    if hi == lo:
        t = 0.5
    else:
        t = (v - lo) / (hi - lo)
    t = max(0, min(1, t))
    if not kladne_dobre:
        t = 1 - t
    r = int(192 + (46 - 192) * t)
    g = int(57 + (125 - 57) * t)
    b = int(43 + (91 - 43) * t)
    return f"rgba({r},{g},{b},0.22)"


SLOVNICEK = [
    ("Peněžní tok", "kolik peněz za období skutečně přijde nebo odejde z účtu investora (anglicky cash flow)."),
    ("Čistý příjem (NOI)", "nájem po neobsazenosti a nákladech vlastníka, před splátkami úvěru a daní (Net Operating Income)."),
    ("Krytí splátek (DSCR)", "čistý příjem / splátky úvěru; pod 1 investor doplácí ze svého (Debt Service Coverage Ratio)."),
    ("Výnos vlastních peněz (XIRR)", "roční procento, které investor vydělá na skutečně vložených penězích včetně prodeje (vnitřní výnosové procento)."),
    ("Výnos nemovitosti bez úvěru (IRR)", "totéž pro nemovitost koupenou celou za hotové, před daní."),
    ("Čistá současná hodnota (NPV)", "o kolik korun v dnešních penězích investice překoná požadovaný výnos (Net Present Value)."),
    ("Hotovostní výnos vkladu (cash-on-cash)", "roční peněžní tok po dani / počáteční vklad."),
    ("LTV", "výše úvěru jako podíl z hodnoty nemovitosti (Loan to Value)."),
    ("Ustálený rok", "první celý rok běžného pronájmu po případné rekonstrukci."),
]


def slovnicek_html():
    return "<h2>Vysvětlení pojmů</h2>" + tabulka(["Pojem", "Co znamená"], [[f"<b>{esc(a)}</b>", esc(b)] for a, b in SLOVNICEK], cls="t kv small")


VERDIKT_BARVA = {"odpovídá kritériím": POS, "odpovídá jen za podmínek": "#C98A0B", "neodpovídá": NEG,
                 "nedostatek dat": MUTED, "bez kritérií": NEU}


def sestav(r, znacka=None, barva=NEU):
    m, z = r["meta"], r["scenare"]["zakladni"]
    u, vs = z["ukazatele"], r["vstupy"]
    vd = r["verdikt"]
    vb = VERDIKT_BARVA.get(vd["zaver"], NEU)
    P = []

    # titul
    P.append(f"""
<header class="titul">
  <div class="znacka">{esc(znacka) if znacka else "Investiční analýza nemovitosti"}</div>
  <h1>{esc(m['nemovitost'])}</h1>
  <div class="sub">{esc(m.get('adresa') or '')}</div>
  <div class="sub">Investor: <b>{esc(m.get('investor') or '—')}</b> · Varianta: <b>{esc(m['varianta'])}</b> ·
     Analýza ze dne {esc(m['vytvoreno'])} · Tržní data karty ověřena {esc(m.get('karta_overena') or '—')}</div>
</header>
<section class="verdikt" style="border-color:{vb}">
  <div class="vz" style="background:{vb}">{esc(vd['zaver'].upper())}</div>
  <ul>{''.join(f'<li>{esc(d)}</li>' for d in vd['duvody'])}</ul>
</section>""")

    mk = r["mezni_hodnoty"].get("max_kupni_cena", {}).get("hodnota")
    dl = [
        ("Počáteční vlastní vklad", kc(u["vklad_pocatecni"]), f"z toho rezerva {kc(vs['rezerva'])}"),
        ("Měsíční přebytek / doplatek", kc(u["cf_mesicne_stab"]), f"peněžní tok před daní, {u['stabilizovany_rok']}. rok držení"),
        ("Roční výnos vlastních peněz", pct(u["xirr_ek"]), f"XIRR – vnitřní výnosové procento, {vs['horizont_let']} let vč. prodeje"),
        ("Maximální kupní cena", kc(mk), "splní všechna kritéria investora" if mk else "kritéria nezadána / nesplnitelná"),
        ("Krytí splátek nájmem", num(u["dscr_stab"]) if u["dscr_stab"] is not None else "bez dluhu", "DSCR – kolikrát čistý příjem pokryje splátky"),
        ("Čistě při prodeji", kc(z["prodej"]["cisty_vynos"]) if z.get("prodej") else "—", "po dluhu, nákladech a daních"),
    ]
    P.append('<section class="dlazdice">' + "".join(
        f'<div class="d"><div class="dl">{esc(a)}</div><div class="dv">{b}</div><div class="dp">{esc(c)}</div></div>'
        for a, b, c in dl) + "</section>")

    if vd.get("podminky"):
        P.append("<h2>Podmínky a co ověřit před nákupem</h2><ul class='podm'>" +
                 "".join(f"<li>{esc(p)}</li>" for p in vd["podminky"]) + "</ul>")
    if r.get("varovani"):
        P.append("<div class='warn'><b>Upozornění:</b><ul>" + "".join(f"<li>{esc(w)}</li>" for w in r["varovani"]) + "</ul></div>")

    P.append(slovnicek_html())

    # strategie a vstupy
    uv = vs["uver"]
    var = vs["varianta"]
    fin = (f"úvěr {kc(uv['vyse'])} ({pct(uv['ltv'],0)} z ceny – LTV, poměr úvěru k hodnotě), sazba {pct(uv['sazba'],2)}, fixace {uv['fixace_let']} let, "
           f"splatnost {uv['splatnost_let']} let, po fixaci {pct(uv['sazba_po_fixaci'],2)}") if uv["pouzit"] else "bez úvěru"
    krit = vs["kriteria"] or {}
    krit_txt = ", ".join(filter(None, [
        f"max. doplatek {kc(krit['max_doplatek_mesicne'])}/měs." if krit.get("max_doplatek_mesicne") is not None else None,
        f"roční výnos vlastních peněz (XIRR) ≥ {pct(krit['min_xirr'])}" if krit.get("min_xirr") is not None else None,
        f"krytí splátek (DSCR) ≥ {num(krit['min_dscr'])}" if krit.get("min_dscr") is not None else None,
        f"roční hotovostní výnos vkladu (cash-on-cash) ≥ {pct(krit['min_cash_on_cash'])}" if krit.get("min_cash_on_cash") is not None else None])) or "nezadána"
    P.append("<h2>Investor a strategie</h2>")
    P.append(tabulka(["Parametr", "Hodnota"], [
        ["Strategie", f"Koupit, {esc(var.get('nazev','').lower())}, dlouhodobě pronajímat, prodat po {vs['horizont_let']} letech"],
        ["Kupní cena", kc(vs["kupni_cena"])],
        ["Vlastní kapitál k dispozici", kc(vs["kapital"])],
        ["Financování", esc(fin)],
        ["Daně", esc(f"FO § 9, sazba {pct(vs['dane']['sazba'],0)}, metoda výdajů: {'paušál 30 %' if m['metoda_vydaju']=='pausal' else 'skutečné výdaje vč. odpisů'}")],
        ["Správa", esc("vlastní" if (vs["sprava"] or {}).get("typ", "vlastni") == "vlastni" else f"správce {pct(vs['sprava'].get('pct',0))} z nájmu")],
        ["Kritéria investora", esc(krit_txt)],
        ["Rekonstrukce", f"{kc(var.get('rekonstrukce') or 0)} + vybavení {kc(var.get('vybaveni') or 0)}, odstávka {var.get('odstavka_mesice',0)} měs."],
        ["Výchozí nájem", kc(z["parametry"]["najem"]) + " měsíčně bez služeb"],
    ], cls="t kv"))

    # zdroje a užití
    pol = [[esc(t.get("nazev")), kc(t.get("castka"))] for t in (vs.get("transakcni_polozky") or [])]
    P.append("<h2>Kolik peněz investice potřebuje</h2><div class='cols'><div>")
    P.append(tabulka(["Užití peněz", "Kč"], [
        ["Kupní cena", kc(vs["kupni_cena"])], *pol,
        ["Poplatky úvěru", kc(uv["poplatky_jednorazove"])],
        ["Rekonstrukce", kc(var.get("rekonstrukce") or 0)], ["Vybavení", kc(var.get("vybaveni") or 0)],
        ["Vlastní rezerva (není náklad)", kc(vs["rezerva"])],
        ["<b>Celkem</b>", f"<b>{kc(u['vklad_pocatecni'] + uv['vyse'])}</b>"]], cls="t num"))
    P.append("</div><div>")
    P.append(tabulka(["Zdroje peněz", "Kč"], [
        ["Úvěr", kc(uv["vyse"])], ["Vlastní vklad", kc(u["vklad_pocatecni"])],
        ["<b>Celkem</b>", f"<b>{kc(u['vklad_pocatecni'] + uv['vyse'])}</b>"],
        ["Další vklady v průběhu (základ)", kc(u["vklady_dalsi"])],
        ["Další vklady v průběhu (kombinovaný stres)", kc(r["scenare"]["kombinovany_stres"]["ukazatele"]["vklady_dalsi"])],
        ["Rezerva pokryje výpadek nájmu", f"{num(u['rezerva_pokryje_mesicu'],1)} měsíce" if u['rezerva_pokryje_mesicu'] else "—"]], cls="t num"))
    P.append("</div></div>")

    # výnosy nemovitosti a kapitálu
    P.append("<h2>Výnos nemovitosti a výnos vlastních peněz</h2>")
    P.append(tabulka(["Ukazatel", "Hodnota", "Co to znamená"], [
        ["Hrubý výnos z kupní ceny", pct(u["hruby_vynos_z_ceny"], 2), "roční nájem při plné obsazenosti / kupní cena"],
        ["Hrubý výnos z celkových nákladů", pct(u["hruby_vynos_z_nakladu"], 2), "včetně transakcí, rekonstrukce a vybavení"],
        ["Čistý provozní výnos", pct(u["cisty_provozni_vynos"], 2), f"čistý provozní příjem (NOI – nájem po nákladech vlastníka, před splátkami a daní) {kc(u['noi_stab'])} / celkové náklady, {u['stabilizovany_rok']}. rok"],
        ["Roční výnos nemovitosti bez úvěru", pct(u["irr_projekt_pred_dani"], 2), "IRR (vnitřní výnosové procento) nemovitosti samotné před daní, vč. prodeje"],
        ["Roční výnos vlastních peněz", pct(u["xirr_ek"], 2), "XIRR (vnitřní výnosové procento) ze skutečných vkladů a výplat investora vč. prodeje" + (f" – {u['xirr_poznamka']}" if u.get("xirr_poznamka") else "")],
        ["Čistá současná hodnota", kc(u["npv_ek"]), f"NPV – o kolik investice překoná požadovaný výnos {pct(vs.get('diskont', 0.07))}, v dnešních penězích"],
        ["Roční hotovostní výnos vkladu", pct(u["cash_on_cash_stab"], 2), "cash-on-cash – roční peněžní tok po dani / počáteční vklad"],
        ["Celkový zisk / násobek kapitálu", f"{kc(u['celkovy_zisk'])} / {num(u['nasobek_kapitalu'])}×", "výplaty minus vklady za celou dobu"],
        ["Návratnost bez prodeje", f"{num(u['navratnost_bez_prodeje_let'],1)} let" if u["navratnost_bez_prodeje_let"] else "nedojde v horizontu", "kdy provozní výplaty vrátí počáteční vklad"],
    ]))

    P.append(f"<h2>Peněžní tok a majetek v čase</h2><img src='{graf_cf(z, barva)}'><img src='{graf_majetek(z, barva)}'>")
    P.append(f"<img src='{graf_rozklad(z, barva)}'><p class='pozn'>{esc(z['rozklad']['poznamka'])}</p>")

    # roční model
    P.append("<h2>Roční model (základní scénář)</h2>")
    hl = ["Rok", "Inkaso nájmu", "Provoz", "Čistý příjem", "Úrok", "Jistina", "Obnova / vstup", "Daň", "Tok po dani", "Zůstatek úvěru", "Hodnota"]
    rows = [[str(x["rok"]), tis(x["inkaso"]), tis(x["provoz"]), tis(x["noi"]), tis(x["urok"]), tis(x["jistina"]),
             tis(x["obnova"] + x["vstupni_investice"]), tis(x["dan_platba"]),
             f"<b style='color:{POS if x['cf_po_dani']>=0 else NEG}'>{tis(x['cf_po_dani'])}</b>",
             tis(x["zustatek_uveru"]), tis(x["hodnota"])] for x in z["roky"]]
    P.append(tabulka(hl, rows, cls="t num small"))

    # prodej
    pr = z.get("prodej")
    if pr:
        P.append("<h2>Prodej na konci držby</h2>")
        P.append(tabulka(["Položka", "Kč"], [
            ["Prodejní cena (odhad)", kc(pr["cena"])], ["Prodejní náklady", kc(-pr["naklady"])],
            ["Splacení zbývajícího úvěru", kc(-pr["splaceni_uveru"])],
            ["Daň z příjmu z prodeje", kc(-pr["dan_z_prodeje"]) + (" (osvobozeno – držba ≥ 10 let, ověřit podmínky)" if pr["osvobozeno"] else "")],
            ["Nezaplacená daň z nájmu", kc(-pr["dan_z_prijmu_nezaplacena"])],
            ["Uvolněná vlastní rezerva", kc(pr["uvolnena_hotovost"])],
            ["<b>Čistě investorovi</b>", f"<b>{kc(pr['cisty_vynos'])}</b>"]], cls="t kv"))

    # scénáře
    P.append("<h2>Scénáře</h2>")
    sc = r["scenare"]
    klice = list(sc.keys())
    def radek(nazev, f):
        return [nazev] + [f(sc[k]) for k in klice]
    P.append(tabulka(["Ukazatel"] + [sc[k]["scenar"] for k in klice], [
        radek("Nájem měsíčně", lambda s: kc(s["parametry"]["najem"])),
        radek("Neobsazenost (měs./rok)", lambda s: num(s["parametry"]["neobsazenost_mesicu_rocne"], 2)),
        radek("Měsíce bez inkasa (neplatič)", lambda s: str(s["parametry"]["mesice_bez_inkasa"])),
        radek("Rekonstrukce", lambda s: kc(s["parametry"]["rekonstrukce"])),
        radek("Sazba po fixaci", lambda s: pct(s["parametry"]["sazba_po_fixaci"], 2)),
        radek("Růst cen ročně", lambda s: pct(s["parametry"]["rust_cen"], 1)),
        radek("Měsíčně přebytek / doplatek", lambda s: kc(s["ukazatele"]["cf_mesicne_stab"])),
        radek("Krytí splátek (DSCR)", lambda s: num(s["ukazatele"]["dscr_stab"])),
        radek("Vklady celkem", lambda s: kc(s["ukazatele"]["vklady_celkem"])),
        radek("Prodejní cena", lambda s: kc(s["prodej"]["cena"]) if s.get("prodej") else "—"),
        radek("Výnos vlastních peněz (XIRR)", lambda s: pct(s["ukazatele"]["xirr_ek"], 1)),
        radek("Celkový zisk", lambda s: kc(s["ukazatele"]["celkovy_zisk"])),
    ], cls="t num small"))
    P.append(f"<img src='{graf_scenare(sc, barva)}'>")
    P.append("<p class='pozn'>Scénáře nejsou pravděpodobnostní předpověď; ukazují, jak investice reaguje na horší nebo lepší předpoklady. "
             "Kombinovaný stres: nájem −10 %, 3 měsíce bez inkasa ve 2. roce nájmu, sazba po fixaci +2 p. b., rekonstrukce +20 %, prodejní cena −15 %.</p>")

    # citlivost
    cit = r["citlivost"]
    a = cit["najem_x_sazba"]
    vals = [v for row in a["data"] for v in row]
    lo, hi = min(vals), max(vals)
    th = "<th>Nájem \\ sazba</th>" + "".join(f"<th>{pct(s,1)}</th>" for s in a["sloupce_sazba"])
    tr = "".join("<tr><td><b>" + kc(n) + "</b></td>" + "".join(
        f"<td style='background:{heat(v, lo, hi)}'>{kc(v)}</td>" for v in row) + "</tr>"
        for n, row in zip(a["radky_najem"], a["data"]))
    P.append(f"<h2>Citlivost</h2><p class='pozn'>Měsíční peněžní tok před daní v ustáleném roce podle nájmu a úrokové sazby:</p>"
             f"<table class='t num small'><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>")
    b = cit["cena_x_hodnota"]
    vals = [v for row in b["data"] for v in row if v is not None]
    lo, hi = (min(vals), max(vals)) if vals else (0, 1)
    th = "<th>Kupní cena \\ prodejní hodnota</th>" + "".join(f"<th>{'+' if h>=1 else ''}{pct(h-1,1)}</th>" for h in b["sloupce_hodnota_nasobek"])
    tr = "".join("<tr><td><b>" + kc(c) + "</b></td>" + "".join(
        f"<td style='background:{heat(v, lo, hi)}'>{pct(v,1)}</td>" for v in row) + "</tr>"
        for c, row in zip(b["radky_cena"], b["data"]))
    P.append(f"<p class='pozn'>Roční výnos vlastních peněz (XIRR) podle kupní ceny a odchylky prodejní hodnoty od základního scénáře:</p>"
             f"<table class='t num small'><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>")

    # mezní hodnoty
    mh = r["mezni_hodnoty"]
    rows = []
    if "max_kupni_cena" in mh:
        rows.append(["Maximální kupní cena", kc(mh["max_kupni_cena"]["hodnota"]), esc(mh["max_kupni_cena"]["poznamka"])])
    if mh.get("potrebna_sleva_z_inzeratu") is not None:
        rows.append(["Potřebná sleva z inzerované ceny", pct(mh["potrebna_sleva_z_inzeratu"]), ""])
    rows.append(["Nájem pro nulový peněžní tok před daní", kc(mh.get("najem_pro_nulove_cf_pred_dani")), "ustálený rok"])
    rows.append(["Nájem pro nulový peněžní tok po dani", kc(mh.get("najem_pro_nulove_cf_po_dani")), "ustálený rok"])
    if "max_sazba" in mh:
        rows.append(["Nejvyšší únosná sazba", pct(mh["max_sazba"], 2), esc(mh.get("max_sazba_kriterium", ""))])
    rows.append(["Min. prodejní cena pro návrat vkladů", kc(mh.get("min_prodejni_cena_navrat_vkladu")), "výnos vlastních peněz 0 %"])
    if "min_prodejni_cena_cilovy_vynos" in mh:
        rows.append(["Min. prodejní cena pro cílový výnos", kc(mh["min_prodejni_cena_cilovy_vynos"]), f"výnos vlastních peněz {pct(krit.get('min_xirr'))}"])
    if "max_rozpocet_rekonstrukce" in mh:
        rows.append(["Nejvyšší rozpočet rekonstrukce", kc(mh["max_rozpocet_rekonstrukce"]) if mh["max_rozpocet_rekonstrukce"] is not None else "nelze splnit ani bez rekonstrukce", "při zachování kritérií"])
    P.append("<h2>Mezní hodnoty</h2>" + tabulka(["Hodnota", "Výsledek", "Pozn."], rows))

    # daně
    P.append("<h2>Daně (orientační výpočet)</h2>")
    sm = r.get("srovnani_metod_vydaju")
    if sm:
        P.append(tabulka(["Metoda výdajů", "Daň z příjmů celkem", "Výnos vl. peněz (XIRR)", "Čistá souč. hodnota (NPV)"], [
            ["Paušál 30 %" + (" ✔" if sm["vybrano"] == "pausal" else ""), kc(sm["pausal"]["dane"]), pct(sm["pausal"]["xirr"], 2), kc(sm["pausal"]["npv"])],
            ["Skutečné výdaje vč. odpisů" + (" ✔" if sm["vybrano"] == "skutecne" else ""), kc(sm["skutecne"]["dane"]), pct(sm["skutecne"]["xirr"], 2), kc(sm["skutecne"]["npv"])]]))
    dr = z["dane_rocne"]
    P.append(tabulka(["Rok", "Příjmy", "Výdaje", "z toho odpisy", "Základ", "Daň"], [
        [str(y), tis(d["prijmy"]), tis(d["vydaje"]), tis(d["odpisy"]), tis(d["zaklad"]), tis(d["dan"])] for y, d in sorted(dr.items(), key=lambda t: int(t[0]))],
        cls="t num small"))
    P.append("<p class='pozn'>Daň je počítána odděleně pro tuto investici sazbou zadanou investorem, po kalendářních letech, zaplacená v dubnu následujícího roku. "
             "Ztráta z nájmu se převádí do dalších let (max. 5), nevytváří vratku. Skutečná daň závisí na ostatních příjmech, slevách a dalších nájmech téhož vlastníka – "
             "výsledek ověřte s daňovým poradcem.</p>")

    # předpoklady
    P.append("<h2>Předpoklady, zdroje a omezení</h2>")
    if r.get("vychozi"):
        P.append("<p><b>Výchozí hodnoty použité místo chybějících údajů:</b></p>" + tabulka(
            ["Pole", "Hodnota", "Důvod"], [[esc(x["pole"]), esc(hodnota_txt(x["hodnota"])), esc(x["duvod"])] for x in r["vychozi"]]))
    if r.get("prepisy"):
        P.append("<p><b>Údaje karty upravené pro tohoto investora:</b></p>" + tabulka(
            ["Pole", "V kartě", "V analýze"], [[esc(x["pole"]), esc(x["z_karty"]), esc(x["pro_analyzu"])] for x in r["prepisy"]]))
    trh = vs.get("trh") or {}
    P.append(tabulka(["Předpoklad", "Hodnota"], [
        ["Růst nájmu ročně (nízký / základ / vysoký)", rozp(trh.get("rust_najmu_rocne"))],
        ["Růst cen ročně (nízký / základ / vysoký)", rozp(trh.get("rust_cen_rocne"))],
        ["Neobsazenost v měsících za rok (nízká / základ / vysoká)", rozp(trh.get("neobsazenost_mesicu_rocne"), False)],
        ["Neplacení nájmu", pct(trh.get("neplaceni_podil") or 0, 1)],
        ["Inflace nákladů ročně", pct(trh.get("inflace_nakladu_rocne") or 0, 1)],
        ["Prodejní náklady", f"{pct(trh.get('prodej_naklady_pct', 0), 2)} + {kc(trh.get('prodej_naklady_fixni', 0))}"],
    ], cls="t kv small"))
    for t, nazev in (("srovnani_najem", "Srovnatelné nájmy"), ("srovnani_prodej", "Srovnatelné prodeje")):
        s = vs.get(t) or []
        if s:
            P.append(f"<p><b>{nazev}</b> ({len(s)}; nabídkové ceny nejsou realizované prodeje):</p>" + tabulka(
                ["Zdroj", "Datum", "m²", "Stav", "Cena / nájem", "Typ"],
                [[esc(x.get("zdroj")), esc(x.get("datum")), esc(x.get("plocha_m2")), esc(x.get("stav")),
                  kc(x.get("najem") or x.get("cena")), esc(x.get("typ"))] for x in s], cls="t small"))
    zdroje = (vs.get("zdroje_karty") or []) + (vs.get("zdroje_profilu") or [])
    if zdroje:
        P.append("<p><b>Zdroje:</b></p><ul class='small'>" + "".join(
            f"<li>{esc(x.get('popis'))}{' – ' + esc(x.get('url')) if x.get('url') else ''} ({esc(x.get('datum',''))})</li>" for x in zdroje) + "</ul>")
    P.append("<p class='disclaimer'>Tato analýza je modelový výpočet na základě dodaných a dohledaných údajů a uvedených předpokladů. "
             "Není znaleckým posudkem, daňovým, právním ani investičním poradenstvím a nezaručuje budoucí výsledky. Úvěrové podmínky ověřte u banky, "
             "daňové dopady s daňovým poradcem a technický stav prohlídkou.</p>")

    css = CSS.replace("__B__", barva)
    return f"<!doctype html><html lang='cs'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>" \
           f"<title>Investiční analýza</title><style>{css}</style></head><body><main>{''.join(P)}</main></body></html>"


CSS = """
@page { size: A4; margin: 14mm 13mm 16mm 13mm; @bottom-right { content: counter(page) " / " counter(pages); font-size: 8pt; color: #8A94A6; } }
:root { --b: __B__; --t: #1d2433; --m: #5b6578; --l: #e6e9ef; }
* { box-sizing: border-box; }
body { margin: 0; background: #fff; color: var(--t); font: 10pt/1.45 'DejaVu Sans', 'Segoe UI', Arial, sans-serif; }
main { max-width: 820px; margin: 0 auto; padding: 16px; }
.titul { border-bottom: 3px solid var(--b); padding-bottom: 10px; margin-bottom: 12px; }
.znacka { color: var(--b); font-weight: 700; letter-spacing: .06em; text-transform: uppercase; font-size: 8.5pt; }
h1 { font-size: 19pt; margin: 4px 0 2px; }
h2 { font-size: 12.5pt; color: var(--b); margin: 20px 0 8px; border-bottom: 1px solid var(--l); padding-bottom: 3px; page-break-after: avoid; }
.sub { color: var(--m); font-size: 9pt; }
.verdikt { border: 2px solid; border-radius: 6px; padding: 10px 12px; display: flex; gap: 14px; align-items: center; margin: 10px 0; page-break-inside: avoid; }
.vz { color: #fff; font-weight: 700; padding: 8px 12px; border-radius: 4px; white-space: nowrap; font-size: 10pt; }
.verdikt ul { margin: 0; padding-left: 16px; }
.dlazdice { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 12px 0; }
.d { border: 1px solid var(--l); border-top: 3px solid var(--b); border-radius: 4px; padding: 8px 10px; page-break-inside: avoid; }
.dl { color: var(--m); font-size: 8pt; text-transform: uppercase; letter-spacing: .03em; }
.dv { font-size: 14pt; font-weight: 700; margin: 2px 0; }
.dp { color: var(--m); font-size: 7.5pt; }
table.t { width: 100%; border-collapse: collapse; margin: 6px 0 10px; font-size: 9pt; page-break-inside: avoid; }
.t th { background: #f3f5f9; text-align: left; padding: 5px 6px; font-weight: 600; border-bottom: 1px solid #cfd5df; }
.t td { padding: 4px 6px; border-bottom: 1px solid var(--l); vertical-align: top; }
.t.num td:not(:first-child), .t.num th:not(:first-child) { text-align: right; white-space: nowrap; }
.t.kv td:first-child { color: var(--m); width: 38%; }
.small, .t.small { font-size: 8pt; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
img { width: 100%; margin: 6px 0; page-break-inside: avoid; }
.pozn { color: var(--m); font-size: 8.5pt; margin: 2px 0 8px; }
.warn { background: #fff7e6; border-left: 3px solid #C98A0B; padding: 6px 10px; font-size: 9pt; margin: 8px 0; }
.warn ul, .podm { margin: 4px 0; padding-left: 18px; }
.disclaimer { color: var(--m); font-size: 7.5pt; border-top: 1px solid var(--l); padding-top: 8px; margin-top: 18px; }
@media (max-width: 640px) { .dlazdice { grid-template-columns: 1fr 1fr; } .cols { grid-template-columns: 1fr; } .t { font-size: 8pt; } }
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vysledky")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--pdf")
    ap.add_argument("--znacka")
    ap.add_argument("--barva", default=NEU)
    a = ap.parse_args()
    r = json.load(open(a.vysledky, encoding="utf-8"))
    if "scenare" not in r:
        raise SystemExit("Výsledky neobsahují scénáře – analýza skončila chybou: " + "; ".join(r.get("chyby", [])))
    h = sestav(r, a.znacka, a.barva)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(h)
    print("HTML:", a.out)
    if a.pdf:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "zacit" / "scripts"))
        from pdf import html_na_pdf

        try:
            print(f"PDF ({html_na_pdf(a.out, a.pdf)}):", a.pdf)
        except RuntimeError as e:
            raise SystemExit(f"{e} HTML je hotové: {a.out}") from None


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    main()
