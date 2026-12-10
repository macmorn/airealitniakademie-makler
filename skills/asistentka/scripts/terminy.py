#!/usr/bin/env python3
"""Návrh termínů prohlídek z kalendáře makléře, dojezdů a poptávek.

Použití:
    python3 terminy.py --vstup vstup.json

Formát vstupu a výstupu: viz skills/asistentka/references/prohlidky.md.
Pravidla: termíny jen v pracovní době (bez státních svátků), nejdřív 2 h od teď,
žádná kolize s událostmi (ani předběžnými), mezi událostmi rezerva + dojezd,
zájemci o stejnou nemovitost hned po sobě, každá možnost v jiném dni.
Pořadí možností (i volba nejlepšího času v rámci dne): 1) měkká preference
dopoledne/odpoledne (poptavky[i]["preference"]; u skupiny platí, jen když se
shodnou všichni, kdo ji mají; nevyhovující čas má penalizaci, ale smí se použít),
2) kolik dojíždění navíc termín přidá, 3) vzdálenost od nejbližší události téhož
dne (termín navazující na schůzku poblíž vyhrává), 4) dřívější datum a čas.
Skupina s více než 2 poptávkami dostane nejvýš 2 možnosti.
Volitelné pevné okno: poptavky[i]["od"] / ["do"] (YYYY-MM-DD, včetně, pražské dny,
každé může chybět nebo být null). Termíny skupiny smí padnout jen do průniku oken jejích
poptávek, které je mají; dny mimo se přeskočí. Nezbude-li v `dni_dopredu` žádný den,
nemovitost jde do `nevejde_se`. Na rozdíl od měkké `preference` jde o tvrdý filtr.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import casy  # noqa: E402
import dojezdy  # noqa: E402

DNY = ("po", "ut", "st", "ct", "pa", "so", "ne")
KROK = timedelta(minutes=15)
PREDSTIH = timedelta(hours=2)
UTC = timezone.utc
DOMOV = "vychozi"


class Dojezd:
    """Minuty mezi dvěma místy: nejdřív z matice, pak odhad ze souřadnic, jinak 0."""

    def __init__(self, mista: dict, matice: dict, prostredek: str):
        self.mista, self.matice, self.prostredek = mista, matice, prostredek

    def __call__(self, a_id: str | None, b_id: str | None) -> int:
        if a_id is None or b_id is None or a_id == b_id:
            return 0
        klic = f"{a_id}|{b_id}"
        if klic in self.matice:
            return int(self.matice[klic])
        a, b = self.mista.get(a_id), self.mista.get(b_id)
        if not a or not b:
            return 0
        return dojezdy.odhad_minut(a, b, self.prostredek)


def _utc(d: datetime) -> datetime:
    """Aware datetime v UTC: počítání a porovnávání tak běží v reálném čase, ne podle hodin na zdi."""
    return d.astimezone(UTC)


def _hodiny_dne(d: date, hodina: str) -> datetime:
    """Místní pražský čas dne `d` převedený na UTC (hranice dnů a pracovní doby)."""
    return _utc(datetime.combine(d, time.fromisoformat(hodina), casy.TZ))


def _misto(d: datetime) -> str:
    """ISO řetězec v pražském čase s posunem."""
    return d.astimezone(casy.TZ).isoformat()


def planovaci_dny(od: date, pocet: int, doba: dict) -> list[date]:
    dny, d = [], od
    while len(dny) < pocet and (d - od).days < 60:
        if DNY[d.weekday()] in doba and not casy.je_svatek(d):
            dny.append(d)
        d += timedelta(days=1)
    return dny


def _vejde_se(s, e, misto, udalosti, zacatek_dne, dojezd, rezerva) -> bool:
    if not any(u["k"] <= s for u in udalosti) and s < zacatek_dne + timedelta(minutes=dojezd(DOMOV, misto)):
        return False
    for u in udalosti:
        volno_pred = u["k"] + rezerva + timedelta(minutes=dojezd(u["m"], misto)) <= s
        volno_po = e + rezerva + timedelta(minutes=dojezd(misto, u["m"])) <= u["z"]
        if not (volno_pred or volno_po):
            return False
    return True


def _dojezd_navic(s, e, misto, udalosti, dojezd) -> int:
    pred = max((u for u in udalosti if u["k"] <= s), key=lambda u: u["k"], default=None)
    po = min((u for u in udalosti if u["z"] >= e), key=lambda u: u["z"], default=None)
    a = pred["m"] if pred else DOMOV
    b = po["m"] if po else DOMOV
    return dojezd(a, misto) + dojezd(misto, b) - dojezd(a, b)


def _mezera(s, e, udalosti) -> int:
    """Minuty mezi termínem a nejbližší událostí dne; bez událostí velmi mnoho."""
    mezery = [
        min(max(0, (s - u["k"]).total_seconds() / 60) if u["k"] <= s else 10**6,
            max(0, (u["z"] - e).total_seconds() / 60) if u["z"] >= e else 10**6)
        for u in udalosti
    ]
    return int(min(mezery, default=10**6))


def _preference_skupiny(poptavky: list[dict]) -> str | None:
    hodnoty = {p.get("preference") for p in poptavky if p.get("preference")}
    return hodnoty.pop() if len(hodnoty) == 1 else None


def _postih(s: datetime, preference: str | None) -> int:
    if not preference:
        return 0
    dopoledne = s.astimezone(casy.TZ).hour < 12
    return 0 if dopoledne == (preference == "dopoledne") else 1


def _okno_skupiny(poptavky: list[dict]) -> tuple[date | None, date | None]:
    """Průnik oken od/do (včetně) poptávek skupiny; None = bez omezení z dané strany."""
    od = [date.fromisoformat(p["od"]) for p in poptavky if p.get("od")]
    do = [date.fromisoformat(p["do"]) for p in poptavky if p.get("do")]
    return (max(od) if od else None), (min(do) if do else None)


def navrhni(vstup: dict) -> dict:
    n = vstup["nastaveni"]
    nyni = _utc(casy.cas(vstup["nyni"]))
    delka = timedelta(minutes=n.get("delka_min", 30))
    rezerva = timedelta(minutes=n.get("rezerva_min", 15))
    doba = n["pracovni_doba"]
    pocet = n.get("pocet_navrhu", 3)
    dojezd = Dojezd(vstup.get("mista", {}), vstup.get("dojezdy", {}), n.get("prostredek", "auto"))
    udalosti = [
        {"z": _utc(casy.cas(u["zacatek"])), "k": _utc(casy.cas(u["konec"])), "m": u.get("misto_id")}
        for u in vstup.get("udalosti", [])
    ]
    skupiny: dict[str, list[str]] = {}
    poptavky_skupin: dict[str, list[dict]] = {}
    for p in vstup.get("poptavky", []):
        skupiny.setdefault(p["nemovitost_id"], []).append(p["id"])
        poptavky_skupin.setdefault(p["nemovitost_id"], []).append(p)
    dny = planovaci_dny(nyni.astimezone(casy.TZ).date(), n.get("dni_dopredu", 10), doba)

    vysledek = {"navrhy": [], "nevejde_se": []}
    for nid in sorted(skupiny, key=lambda k: (-len(skupiny[k]), k)):
        ids = skupiny[nid]
        blok = delka * len(ids)
        pocet_skupiny = min(pocet, 2) if len(ids) > 2 else pocet
        preference = _preference_skupiny(poptavky_skupin[nid])
        okno_od, okno_do = _okno_skupiny(poptavky_skupin[nid])
        kandidati = []  # (postih, dojezd navíc, mezera, den, začátek) – nejlepší v každém dni
        for d in dny:
            if (okno_od and d < okno_od) or (okno_do and d > okno_do):
                continue
            od_s, do_s = doba[DNY[d.weekday()]]
            zacatek_dne = _hodiny_dne(d, od_s)
            konec_dne = _hodiny_dne(d, do_s)
            den_od, den_do = _hodiny_dne(d, "00:00"), _hodiny_dne(d + timedelta(days=1), "00:00")
            dne = [u for u in udalosti if u["z"] < den_do and u["k"] > den_od]  # i vícedenní události
            nejlepsi, s = None, zacatek_dne
            while s + blok <= konec_dne:
                e = s + blok
                if s >= nyni + PREDSTIH and _vejde_se(s, e, nid, dne, zacatek_dne, dojezd, rezerva):
                    navic = _dojezd_navic(s, e, nid, dne, dojezd)
                    klic = (_postih(s, preference), navic, _mezera(s, e, dne), d, s)
                    if nejlepsi is None or klic < nejlepsi:
                        nejlepsi = klic
                s += KROK
            if nejlepsi:
                kandidati.append(nejlepsi)
        vybrane = sorted(kandidati)[:pocet_skupiny]
        if not vybrane:
            vysledek["nevejde_se"].append(nid)
            continue
        moznosti = []
        for _, navic, _, _, s in vybrane:
            sloty = [
                {"poptavka_id": pid, "zacatek": _misto(s + delka * i), "konec": _misto(s + delka * (i + 1))}
                for i, pid in enumerate(ids)
            ]
            moznosti.append({"zacatek": _misto(s), "konec": _misto(s + blok), "dojezd_navic_min": navic, "sloty": sloty})
            udalosti.append({"z": s, "k": s + blok, "m": nid})  # předběžně blokuje další nemovitosti
        vysledek["navrhy"].append({"nemovitost_id": nid, "poptavky": ids, "moznosti": moznosti})
    return vysledek


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--vstup", required=True)
    a = p.parse_args(argv)
    with open(a.vstup, encoding="utf-8") as f:
        print(json.dumps(navrhni(json.load(f)), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
