"""Testy pro poradi.py. Spuštění: python3 -m unittest discover -s skills/marketingove-materialy/scripts"""

import copy
import json
import os
import unittest

import poradi as p

with open(os.path.join(os.path.dirname(__file__), "..", "assets", "fotky-priklad.json"), encoding="utf-8") as f:
    PRIKLAD = json.load(f)


def s(**zmeny):
    d = copy.deepcopy(PRIKLAD)
    d.update(zmeny)
    return d


def prehod(d, i, j):
    d["fotky"][i]["poradi"], d["fotky"][j]["poradi"] = d["fotky"][j]["poradi"], d["fotky"][i]["poradi"]
    return d


class TestPoradi(unittest.TestCase):
    def test_priklad_bez_chyb(self):
        self.assertEqual(p.kontroluj(PRIKLAD)["chyby"], [])

    def test_pudorys_na_titulu(self):
        d = prehod(copy.deepcopy(PRIKLAD), 0, 6)
        self.assertTrue(any("Titulní" in c for c in p.kontroluj(d)["chyby"]))

    def test_penb_brzy(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][1]["typ"] = "penb"
        self.assertTrue(any("PENB" in c for c in p.kontroluj(d)["chyby"]))

    def test_malo_fotek(self):
        d = s(fotky=PRIKLAD["fotky"][:2])
        self.assertTrue(any("aspoň 3" in c for c in p.kontroluj(d)["chyby"]))

    def test_chybi_exterier(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][5]["typ"] = "interier"
        self.assertTrue(any("exteriéru" in c for c in p.kontroluj(d)["chyby"]))

    def test_pozemek_nepotrebuje_interier(self):
        d = copy.deepcopy(PRIKLAD)
        d["druh_nemovitosti"] = "pozemek"
        for f in d["fotky"][:6]:
            f["typ"] = "exterier"
        self.assertEqual(p.kontroluj(d)["chyby"], [])

    def test_duplicita(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][2]["soubor"] = d["fotky"][1]["soubor"]
        self.assertTrue(any("víckrát" in c for c in p.kontroluj(d)["chyby"]))

    def test_dira_v_poradi(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][3]["poradi"] = 9
        self.assertTrue(any("bez mezer" in c for c in p.kontroluj(d)["chyby"]))

    def test_neznamy_typ(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][1]["typ"] = "kuchyn"
        self.assertTrue(any("neznámý typ" in c for c in p.kontroluj(d)["chyby"]))

    def test_upozorneni_vizualizace_a_pocet(self):
        u = " | ".join(p.kontroluj(PRIKLAD)["upozorneni"])
        self.assertIn("vizualizace", u)
        self.assertIn("málo", u)

    def test_nazvy_souboru(self):
        nazvy = [n["nazev"] for n in p.kontroluj(PRIKLAD)["nazvy"]]
        self.assertEqual(nazvy[0], "01-obyvaci-pokoj.jpg")
        self.assertEqual(nazvy[3], "04-loznice-vizualizace.jpg")
        self.assertEqual(nazvy[6], "07-pudorys.jpg")

    def test_vizualizace_bez_originalu(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][3]["original"] = 9
        self.assertTrue(any("originál" in c for c in p.kontroluj(d)["chyby"]))

    def test_vizualizace_daleko_od_originalu(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][3]["original"] = 1
        self.assertEqual(p.kontroluj(d)["chyby"], [])
        self.assertTrue(any("hned za" in u for u in p.kontroluj(d)["upozorneni"]))

    def test_vizualizace_na_titulu(self):
        d = copy.deepcopy(PRIKLAD)
        d["fotky"][0]["vizualizace"] = True
        self.assertTrue(any("Titulní fotka nesmí" in c for c in p.kontroluj(d)["chyby"]))

    def test_prazdny_vyber(self):
        self.assertTrue(p.kontroluj({"fotky": []})["chyby"])

    def test_cli_kod(self):
        cesta = os.path.join(os.path.dirname(__file__), "..", "assets", "fotky-priklad.json")
        self.assertEqual(p.main(["poradi.py", cesta]), 0)
        self.assertEqual(p.main(["poradi.py"]), 2)


if __name__ == "__main__":
    unittest.main()
