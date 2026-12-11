"""Testy pro stav.py."""

import tempfile
import unittest
from pathlib import Path

import stav

VSTUP = {
    "aktualizovano": "2026-12-14T07:05:00+01:00",
    "nemovitost": {"adresa": "Vinohradská 12, Praha 2", "faze": "inzerce", "navrh_faze": "rezervace", "cena": 8490000, "druh": "prodej"},
    "ukoly": [
        {"nazev": "Doplnit PENB", "termin": "2026-12-18", "stav": "otevreny"},
        {"nazev": "Fotky", "termin": None, "stav": "pripraveno"},
        {"nazev": "Hotová věc", "termin": "2026-12-01", "stav": "hotovo"},
    ],
    "prohlidky": [
        {"zacatek": "2026-12-16T16:00:00+01:00", "stav": "potvrzeno", "klient": "Dvořák"},
        {"zacatek": "2026-12-17T10:00:00+01:00", "stav": "zruseno", "klient": "Malá"},
    ],
    "udalosti": [{"datum": "2026-12-13T18:20:00+01:00", "text": "Nová poptávka ze Sreality (Dvořák)"}],
}


class TestStav(unittest.TestCase):
    def test_cena_jako_retezec(self):
        self.assertEqual(stav._kc("8490000"), "8 490 000 Kč")
        self.assertEqual(stav._kc(8490000.4), "8 490 000 Kč")

    def test_obsah(self):
        md = stav.vykresli(VSTUP)
        self.assertIn("# Stav zakázky – Vinohradská 12, Praha 2", md)
        self.assertIn("ručně sem nepište", md)
        self.assertIn("**Fáze:** Inzerce a prohlídky (navrženo: Rezervace)", md)
        self.assertIn("**Cena:** 8 490 000 Kč", md)
        self.assertIn("- [ ] Doplnit PENB (do 18. 12. 2026)", md)
        self.assertIn("- [ ] Fotky – připraveno, zkontrolujte", md)
        self.assertNotIn("Hotová věc", md)
        self.assertIn("- 16. 12. 2026 16:00 – Dvořák (potvrzeno)", md)
        self.assertNotIn("Malá", md)
        self.assertIn("- 13. 12. 2026 – Nová poptávka ze Sreality (Dvořák)", md)

    def test_razeni_podle_skutecneho_casu(self):
        v = dict(VSTUP)
        v["prohlidky"] = [
            {"zacatek": "2026-12-16T15:30:00+00:00", "stav": "potvrzeno", "klient": "Pozdější"},  # 16:30 Praha
            {"zacatek": "2026-12-16T16:00:00+01:00", "stav": "potvrzeno", "klient": "Dřívější"},
        ]
        v["udalosti"] = [
            {"datum": "2026-12-13T15:30:00+00:00", "text": "Novější"},  # 16:30 Praha
            {"datum": "2026-12-13T16:00:00+01:00", "text": "Starší"},
        ]
        md = stav.vykresli(v)
        self.assertLess(md.index("Dřívější"), md.index("Pozdější"))
        self.assertLess(md.index("Novější"), md.index("Starší"))

    def test_minule_prohlidky_se_nevypisuji(self):
        v = dict(VSTUP)
        v["prohlidky"] = [
            {"zacatek": "2026-12-13T10:00:00+01:00", "stav": "potvrzeno", "klient": "Proběhlý"},
            {"zacatek": "2026-12-16T16:00:00+01:00", "stav": "potvrzeno", "klient": "Budoucí"},
        ]
        md = stav.vykresli(v)
        self.assertNotIn("Proběhlý", md)
        self.assertIn("Budoucí", md)

    def test_cena_pronajmu_mesicne(self):
        v = dict(VSTUP)
        v["nemovitost"] = dict(VSTUP["nemovitost"], druh="pronajem", cena=24000)
        self.assertIn("**Cena:** 24 000 Kč měsíčně", stav.vykresli(v))

    def test_cena_se_zaokrouhluje(self):
        self.assertEqual(stav._kc(1999.7), "2 000 Kč")

    def test_prazdne(self):
        md = stav.vykresli({"aktualizovano": "2026-12-14T07:05:00+01:00", "nemovitost": {"adresa": "X 1", "faze": "nabor"}})
        self.assertIn("**Fáze:** Nábor", md)
        self.assertIn("Žádné otevřené úkoly.", md)
        self.assertIn("Žádné naplánované prohlídky.", md)

    def test_cli_zapise_soubor(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            vstup = Path(d) / "v.json"
            vstup.write_text(json.dumps(VSTUP), encoding="utf-8")
            vystup = Path(d) / "Novák – Vinohradská 12" / "stav.md"
            self.assertEqual(stav.main(["--vstup", str(vstup), "--vystup", str(vystup)]), 0)
            self.assertIn("Inzerce a prohlídky", vystup.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
