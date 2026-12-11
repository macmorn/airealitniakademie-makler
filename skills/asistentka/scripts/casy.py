#!/usr/bin/env python3
"""Společná práce s časem pro skripty asistentky. Časové pásmo makléře je Europe/Prague."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Prague")
# Státní svátky a ostatní svátky ČR s pevným datem (měsíc, den).
PEVNE_SVATKY = {(1, 1), (5, 1), (5, 8), (7, 5), (7, 6), (9, 28), (10, 28), (11, 17), (12, 24), (12, 25), (12, 26)}


def cas(text: str) -> datetime:
    """ISO 8601 → datetime s časovým pásmem; bez posunu se bere jako pražský čas."""
    d = datetime.fromisoformat(text)
    return d if d.tzinfo else d.replace(tzinfo=TZ)


def velikonocni_nedele(rok: int) -> date:
    """Gregoriánský výpočet (anonymní algoritmus)."""
    a = rok % 19
    b, c = divmod(rok, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mesic, den = divmod(h + l - 7 * m + 114, 31)
    return date(rok, mesic, den + 1)


def je_svatek(d: date) -> bool:
    if (d.month, d.day) in PEVNE_SVATKY:
        return True
    v = velikonocni_nedele(d.year)
    return d in (v - timedelta(days=2), v + timedelta(days=1))


def je_pracovni_den(d: date) -> bool:
    return d.weekday() < 5 and not je_svatek(d)


def pracovni_dny_mezi(od: date, do: date) -> int:
    """Počet pracovních dnů v intervalu (od, do]."""
    pocet, d = 0, od + timedelta(days=1)
    while d <= do:
        if je_pracovni_den(d):
            pocet += 1
        d += timedelta(days=1)
    return pocet
