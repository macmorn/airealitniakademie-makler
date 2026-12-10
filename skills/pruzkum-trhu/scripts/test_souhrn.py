"""Testy pro souhrn.py. Spuštění: python3 -m unittest discover -s skills/pruzkum-trhu/scripts"""

import copy
import io
import json
import os
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stdout

import souhrn

PRIKLAD = os.path.join(os.path.dirname(__file__), "..", "assets", "priklad.json")


def inzerat(id_, cena, plocha, **dalsi):
    zaklad = {
        "id": id_,
        "url": f"https://priklad.invalid/detail/{id_}",
        "druh": "prodej",
        "cenova_baze": "nabidka",
        "cena_kc": cena,
        "cena_konecna": True,
        "plocha_m2": plocha,
        "typ_plochy": "uzitna",
        "vlastnictvi": "osobni",
        "dispozice": "2+kk",
        "lokalita": f"Praha 2, ulice {id_}",
        "datum_pristupu": "2026-12-10",
        "fotky_prohlednute": ["1 obývací pokoj", "4 kuchyň", "6 koupelna"],
        "zarazeno": True,
    }
    zaklad.update(dalsi)
    return zaklad


def data(*inzeraty):
    return {
        "verze": 1,
        "datum": "2026-12-10",
        "subjekt": {
            "typ": "byt",
            "dispozice": "2+kk",
            "plocha_m2": 50.0,
            "typ_plochy": "uzitna",
            "vlastnictvi": "osobni",
            "lokalita": "Praha 2 – Vinohrady",
        },
        "inzeraty": list(inzeraty),
    }


class TestFormaty(unittest.TestCase):
    def test_kc_a_mil(self):
        self.assertEqual(souhrn.kc(7790000), "7 790 000 Kč")
        self.assertEqual(souhrn.mil_kc(7_500_000), "7,50")
        self.assertEqual(souhrn.datum_cz("2026-09-08"), "8. 9. 2026")


class TestVypocet(unittest.TestCase):
    def test_median_a_kvartily(self):
        # 100, 110, 120, 130, 140 tis. Kč/m² při 50 m²
        v = souhrn.spocitej(
            data(*[inzerat(f"a{i}", c * 50, 50) for i, c in enumerate([100e3, 110e3, 120e3, 130e3, 140e3])])
        )
        g = v["skupiny"][0]
        self.assertEqual(g["pocet"], 5)
        self.assertEqual(g["za_m2"], {"nizka": 110000, "zakladni": 120000, "vysoka": 130000})
        self.assertEqual(g["pro_subjekt"], {"nizka": 5500000, "zakladni": 6000000, "vysoka": 6500000})

    def test_malo_srovnani_bere_minimum_a_maximum(self):
        v = souhrn.spocitej(data(inzerat("a", 5_000_000, 50), inzerat("b", 6_000_000, 50)))
        g = v["skupiny"][0]
        self.assertEqual(g["za_m2"]["nizka"], 100000)
        self.assertEqual(g["za_m2"]["vysoka"], 120000)
        self.assertTrue(any("jen 2 srovnání" in u for u in v["upozorneni"]))

    def test_jiny_typ_plochy_se_nepocita(self):
        v = souhrn.spocitej(data(inzerat("a", 6_000_000, 50), inzerat("b", 9_000_000, 50, typ_plochy="celkova")))
        self.assertEqual(v["skupiny"][0]["inzeraty"], ["a"])
        self.assertTrue(any("jiný typ plochy" in u for u in v["upozorneni"]))

    def test_nabidky_a_prodeje_se_nemichaji(self):
        v = souhrn.spocitej(
            data(inzerat("a", 6_000_000, 50), inzerat("b", 5_500_000, 50, cenova_baze="prodej_dolozeny"))
        )
        baze = {g["cenova_baze"] for g in v["skupiny"]}
        self.assertEqual(baze, {"nabidka", "prodej_dolozeny"})
        self.assertTrue(all(g["pocet"] == 1 for g in v["skupiny"]))

    def test_vyrazene_se_nepocita(self):
        v = souhrn.spocitej(data(inzerat("a", 6_000_000, 50), inzerat("b", 1_000_000, 50, zarazeno=False)))
        self.assertEqual(v["pocet_kandidatu"], 2)
        self.assertEqual(v["pocet_zarazenych"], 1)

    def test_najem_za_m2_mesicne(self):
        n = inzerat("r", 18_000, 50, druh="pronajem", cena_konecna=None)
        v = souhrn.spocitej(data(n))
        g = v["skupiny"][0]
        self.assertEqual(g["za_m2"]["zakladni"], 360)
        self.assertEqual(g["pro_subjekt"]["zakladni"], 18000)
        self.assertFalse(any("provizi" in u for u in v["upozorneni"]))


class TestDuplicity(unittest.TestCase):
    def test_stejny_odkaz_je_jista_duplicita(self):
        a = inzerat("a", 6_000_000, 50)
        b = inzerat("b", 6_000_000, 50, url=a["url"].upper() + "/")
        v = souhrn.spocitej(data(a, b))
        self.assertEqual(v["skupiny"][0]["inzeraty"], ["a"])
        self.assertTrue(any("duplicita inzerátu a" in u for u in v["upozorneni"]))

    def test_oznacena_duplicita(self):
        v = souhrn.spocitej(data(inzerat("a", 6_000_000, 50), inzerat("b", 6_100_000, 52, duplicita_s="a")))
        self.assertEqual(v["skupiny"][0]["inzeraty"], ["a"])

    def test_podobne_inzeraty_jen_upozorni(self):
        a = inzerat("a", 6_000_000, 50.0, lokalita="Praha 2, Slezská")
        b = inzerat("b", 6_030_000, 50.6, lokalita="Praha 2, Slezská")
        v = souhrn.spocitej(data(a, b))
        self.assertEqual(v["skupiny"][0]["pocet"], 2)
        self.assertTrue(any("mohou být tatáž nemovitost" in u for u in v["upozorneni"]))


class TestUpozorneni(unittest.TestCase):
    def test_bez_fotek_cena_bez_provize_jine_vlastnictvi_stare(self):
        n = inzerat(
            "a",
            6_000_000,
            50,
            fotky_prohlednute=[],
            cena_konecna=None,
            vlastnictvi="druzstevni",
            datum_pristupu="2026-09-01",
        )
        u = " ".join(souhrn.spocitej(data(n))["upozorneni"])
        for text in ("fotky neověřeny", "provizi a DPH", "jiné vlastnictví", "před 100 dny"):
            self.assertIn(text, u)

    def test_jeden_projekt_prevazuje(self):
        v = souhrn.spocitej(
            data(
                *[inzerat(f"p{i}", 6_000_000 + i * 1000, 50, projekt="Rezidence X") for i in range(3)],
                inzerat("z", 6_500_000, 50),
            )
        )
        self.assertTrue(any("Rezidence X" in u for u in v["upozorneni"]))


class TestVstup(unittest.TestCase):
    def test_chybi_typ_plochy_subjektu(self):
        d = data(inzerat("a", 6_000_000, 50))
        del d["subjekt"]["typ_plochy"]
        with self.assertRaises(souhrn.ChybaVstupu):
            souhrn.spocitej(d)

    def test_neznama_baze(self):
        with self.assertRaises(souhrn.ChybaVstupu):
            souhrn.spocitej(data(inzerat("a", 6_000_000, 50, cenova_baze="odhad")))

    def test_cli_vraci_2_pri_chybe(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump({"datum": "2026-12-10"}, f)
        try:
            with redirect_stdout(io.StringIO()), unittest.mock.patch("sys.stderr", io.StringIO()):
                self.assertEqual(souhrn.main([f.name]), 2)
        finally:
            os.unlink(f.name)


class TestPriklad(unittest.TestCase):
    def test_priklad_projde_a_vypise_markdown(self):
        vystup = io.StringIO()
        with redirect_stdout(vystup):
            self.assertEqual(souhrn.main([PRIKLAD]), 0)
        text = vystup.getvalue()
        self.assertIn("# Průzkum trhu k 10. 12. 2026", text)
        self.assertIn("Jde o nabídkové ceny", text)
        self.assertIn("mil. Kč", text)

    def test_priklad_je_nezmeneny_vstup(self):
        d = souhrn.nacti(PRIKLAD)
        puvodni = copy.deepcopy(d)
        souhrn.spocitej(d)
        self.assertEqual(d, puvodni)


if __name__ == "__main__":
    unittest.main()
