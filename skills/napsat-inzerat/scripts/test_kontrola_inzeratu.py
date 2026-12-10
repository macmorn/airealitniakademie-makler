"""Testy pro kontrola_inzeratu.py. Spuštění: python3 -m unittest discover -s skills/napsat-inzerat/scripts"""

import copy
import json
import os
import unittest

import kontrola_inzeratu as k

with open(os.path.join(os.path.dirname(__file__), "..", "assets", "priklad.json"), encoding="utf-8") as f:
    PRIKLAD = json.load(f)


def s_upravou(**zmeny):
    d = copy.deepcopy(PRIKLAD)
    d.update(zmeny)
    return d


def chyby(d):
    return " | ".join(k.kontroluj(d).chyby)


class TestPriklad(unittest.TestCase):
    def test_priklad_nema_chyby(self):
        self.assertEqual(k.kontroluj(PRIKLAD).chyby, [])

    def test_opraveny_popis_nema_upozorneni_na_predlozky(self):
        d = s_upravou(popis=k.nezlomitelne_mezery(PRIKLAD["popis"]))
        self.assertFalse(any("nezlomitelná" in u for u in k.kontroluj(d).upozorneni_seznam))


class TestPovinnaPole(unittest.TestCase):
    def test_chybi_penb(self):
        self.assertIn("PENB", chyby(s_upravou(penb={})))

    def test_penb_bez_prukazu_musi_byt_g(self):
        self.assertIn("třída G", chyby(s_upravou(penb={"trida": "C", "prukaz_dodan": False})))
        self.assertEqual(chyby(s_upravou(penb={"trida": "G", "prukaz_dodan": False})), "")

    def test_ic(self):
        self.assertIn("kontrolní", chyby(s_upravou(zprostredkovatel={"jmeno": "X", "ic": "12345678"})))
        self.assertIn("8 číslic", chyby(s_upravou(zprostredkovatel={"jmeno": "X", "ic": "1234"})))

    def test_cena_musi_byt_konecna(self):
        self.assertIn("konečná", chyby(s_upravou(cena_konecna=None)))

    def test_info_v_rk(self):
        self.assertIn("info v RK", chyby(s_upravou(poznamka_k_cene="Info v RK")))

    def test_pronajem_bez_data_nastehovani(self):
        self.assertIn("nastěhování", chyby(s_upravou(druh="pronajem")))

    def test_bez_plochy_s_typem(self):
        self.assertIn("hlavní plocha", chyby(s_upravou(plocha_hlavni_typ=None)))


class TestPopis(unittest.TestCase):
    def popis(self, text):
        return chyby(s_upravou(popis=text))

    def test_styl(self):
        self.assertIn("vykřičník", self.popis("Krásný byt!"))
        self.assertIn("otázku", self.popis("Hledáte byt?"))
        self.assertIn("atd.", self.popis("Sklep, kolárna atd."))
        self.assertIn("SUPER", self.popis("SUPER byt s PENB třídy C"))
        self.assertIn("přijďte", self.popis("Přijďte se podívat."))

    def test_zkratky_nevadi(self):
        self.assertEqual(self.popis("Byt v OV, zálohy SVJ, PENB třída C, MHD blízko."), "")

    def test_kontakty(self):
        self.assertIn("telefon", self.popis("Volat na 777 123 456."))
        self.assertIn("odkaz", self.popis("Více na www.priklad.cz"))
        self.assertEqual(self.popis("Cena 7 490 000 Kč."), "")

    def test_diskriminace(self):
        self.assertIn("diskriminace", self.popis("Nepronajímáme cizincům."))
        self.assertIn("diskriminace", self.popis("Vhodné pro zájemce do 35 let."))

    def test_jmeno_vlastnika(self):
        self.assertIn("vlastníka", self.popis("Byt pana Nováka."))

    def test_delka(self):
        self.assertIn("3000", self.popis("a" * 3001))

    def test_soucet_ploch(self):
        self.assertIn("součet", self.popis("Byt má 61,3 m²."))

    def test_superlativ_jen_upozorni(self):
        d = s_upravou(popis="Nejkrásnější výhled. Nejbližší zastávka 2 minuty.")
        self.assertEqual(k.kontroluj(d).chyby, [])
        upoz = " ".join(k.kontroluj(d).upozorneni_seznam)
        self.assertIn("nejkrásnější", upoz)
        self.assertNotIn("nejbližší", upoz)

    def test_hodnotici_slova_upozorni(self):
        upoz = " ".join(k.kontroluj(s_upravou(popis="Luxusní byt.")).upozorneni_seznam)
        self.assertIn("luxusní", upoz)


class TestCli(unittest.TestCase):
    def test_navratovy_kod(self):
        cesta = os.path.join(os.path.dirname(__file__), "..", "assets", "priklad.json")
        import io
        from contextlib import redirect_stdout

        with redirect_stdout(io.StringIO()):
            self.assertEqual(k.main([cesta]), 0)


if __name__ == "__main__":
    unittest.main()
