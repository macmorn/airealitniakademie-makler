#!/usr/bin/env python3
"""Pracovní kopie složky Nemovitosti z Google Disku: co se od stažení změnilo.

Dovednost stáhne potřebné soubory z Disku do kopie, zapamatuje si jejich stav, pracuje a pak
nechá vypsat, které soubory má uložit zpět. Nic se nemaže: smazané soubory jen ohlásí.

Použití:
    python3 kopie.py --koren /tmp/Nemovitosti zapamatovat
    python3 kopie.py --koren /tmp/Nemovitosti zmeny      # {"nove": [...], "zmenene": [...], "smazane": [...]}
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

STAV = ".kopie.json"
VYNECHAT = (STAV, ".asistentka/")  # pracovní soubory asistentky na Disk nepatří


def otisky(koren: Path) -> dict[str, str]:
    vysledek = {}
    for soubor in sorted(koren.rglob("*")):
        cesta = soubor.relative_to(koren).as_posix()
        if soubor.is_file() and not cesta.startswith(VYNECHAT):
            vysledek[cesta] = hashlib.sha256(soubor.read_bytes()).hexdigest()
    return vysledek


def zapamatovat(koren: Path) -> int:
    stav = otisky(koren)
    (koren / STAV).write_text(json.dumps(stav, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return len(stav)


def zmeny(koren: Path) -> dict[str, list[str]]:
    cesta = koren / STAV
    if not cesta.exists():
        raise FileNotFoundError(f"Chybí {STAV}: nejdřív spusť „zapamatovat“ hned po stažení.")
    pred = json.loads(cesta.read_text(encoding="utf-8"))
    ted = otisky(koren)
    return {
        "nove": [c for c in ted if c not in pred],
        "zmenene": [c for c in ted if c in pred and ted[c] != pred[c]],
        "smazane": [c for c in pred if c not in ted],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pracovní kopie složky Nemovitosti")
    parser.add_argument("--koren", required=True)
    parser.add_argument("prikaz", choices=["zapamatovat", "zmeny"])
    args = parser.parse_args(argv)
    koren = Path(args.koren)
    if args.prikaz == "zapamatovat":
        koren.mkdir(parents=True, exist_ok=True)
        print(json.dumps({"zapamatovano_souboru": zapamatovat(koren)}, ensure_ascii=False))
        return 0
    try:
        print(json.dumps(zmeny(koren), ensure_ascii=False, indent=2))
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main())
