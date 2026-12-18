"""Testy pro nemovitosti.py. Spuštění: python3 -m unittest discover -s skills/zacit/scripts"""

import io
import json
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stdout
from pathlib import Path

import nemovitosti as n


class TestNemovitosti(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.koren = Path(self._tmp.name) / "Nemovitosti"

    def tearDown(self):
        self._tmp.cleanup()

    def spust(self, *argy):
        vystup = io.StringIO()
        with redirect_stdout(vystup):
            kod = n.main(["--koren", str(self.koren), *argy])
        return kod, vystup.getvalue()

    def test_nazev_slozky(self):
        self.assertEqual(n.nazev_slozky("Vinohradská 12, Praha 2", "Novák"), "Novák – Vinohradská 12")
        self.assertEqual(n.nazev_slozky("Lipová 3/5", ""), "Lipová 3-5")

    def test_zalozit_a_seznam(self):
        kod, text = self.spust("zalozit", "--adresa", "Vinohradská 12, Praha 2", "--klient", "Novák", "--typ", "byt")
        self.assertEqual(kod, 0)
        self.assertIn("Založeno", text)
        slozka = self.koren / "Novák – Vinohradská 12"
        self.assertTrue((slozka / "nemovitost.md").exists())
        self.assertIn("Vinohradská 12, Praha 2", (slozka / "nemovitost.md").read_text(encoding="utf-8"))
        (slozka / "pruzkum-trhu.json").write_text("{}", encoding="utf-8")
        _, text = self.spust("seznam")
        self.assertIn("Novák – Vinohradská 12", text)
        self.assertIn("průzkum trhu", text)

    def test_zalozit_dvakrat_nic_neprepise(self):
        self.spust("zalozit", "--adresa", "Slezská 5", "--klient", "Dvořák")
        karta = self.koren / "Dvořák – Slezská 5" / "nemovitost.md"
        karta.write_text("upraveno", encoding="utf-8")
        _, text = self.spust("zalozit", "--adresa", "Slezská 5", "--klient", "Dvořák")
        self.assertIn("Už existuje", text)
        self.assertEqual(karta.read_text(encoding="utf-8"), "upraveno")
        rejstrik = json.loads((self.koren / n.REJSTRIK).read_text(encoding="utf-8"))
        self.assertEqual(len(rejstrik["nemovitosti"]), 1)

    def test_rucne_zalozena_slozka_se_doplni(self):
        (self.koren / "Svoboda – Lipová 3").mkdir(parents=True)
        _, text = self.spust("seznam")
        self.assertIn("Svoboda – Lipová 3", text)
        rejstrik = json.loads((self.koren / n.REJSTRIK).read_text(encoding="utf-8"))
        self.assertEqual(rejstrik["nemovitosti"][0]["slozka"], "Svoboda – Lipová 3")

    def test_najit_bez_diakritiky(self):
        self.spust("zalozit", "--adresa", "Vinohradská 12", "--klient", "Novák")
        self.spust("zalozit", "--adresa", "Slezská 5", "--klient", "Dvořák")
        _, text = self.spust("najit", "vinohradska")
        self.assertIn("Vinohradská", text)
        self.assertNotIn("Slezská", text)

    def test_uzavrena_se_v_seznamu_nezobrazi(self):
        self.spust("zalozit", "--adresa", "Slezská 5", "--klient", "Dvořák")
        self.spust("uzavrit", "Dvořák – Slezská 5")
        _, text = self.spust("seznam")
        self.assertIn("žádné", text)
        _, text = self.spust("seznam", "--vse")
        self.assertIn("uzavřeno", text)

    def test_zaznamenat_plati_i_v_pracovni_kopii_bez_souboru(self):
        # pracovní kopie z Disku: složka je jen prázdná, hotové výstupy zná rejstřík
        self.spust("zalozit", "--adresa", "Vinohradská 12, Praha 2", "--klient", "Novák")
        self.assertEqual(self.spust("zaznamenat", "Novák – Vinohradská 12", "--vystup", "oceneni")[0], 0)
        (self.koren / "Novák – Vinohradská 12" / "nemovitost.md").unlink()
        _, out = self.spust("seznam", "--json")
        radek = json.loads(out)[0]
        self.assertEqual(radek["hotovo"], ["ocenění"])
        self.assertEqual(radek["posledni_zmena"], n.dnes())
        self.assertFalse(radek["chybi_na_disku"])

    def test_zaznamenat_marketing(self):
        self.spust("zalozit", "--adresa", "Vinohradská 12, Praha 2", "--klient", "Novák")
        self.assertEqual(self.spust("zaznamenat", "Novák – Vinohradská 12", "--vystup", "marketing")[0], 0)
        _, out = self.spust("seznam", "--json")
        self.assertEqual(json.loads(out)[0]["hotovo"], ["marketing"])

    def test_zaznamenat_neznamy_vystup(self):
        self.spust("zalozit", "--adresa", "Vinohradská 12, Praha 2", "--klient", "Novák")
        self.assertEqual(self.spust("zaznamenat", "Novák – Vinohradská 12", "--vystup", "letak")[0], 2)

    def test_neznamy_druh(self):
        with redirect_stdout(io.StringIO()), unittest.mock.patch("sys.stderr", io.StringIO()):
            kod = n.main(["--koren", str(self.koren), "zalozit", "--adresa", "X 1", "--druh", "leasing"])
        self.assertEqual(kod, 2)

    def test_prazdny_seznam_nezaklada_koren(self):
        _, text = self.spust("seznam")
        self.assertIn("žádné", text)
        self.assertFalse(self.koren.exists())


if __name__ == "__main__":
    unittest.main()


class TestDiakritika(unittest.TestCase):
    def test_nfd_slozka_se_neduplikuje(self):
        import unicodedata

        with tempfile.TemporaryDirectory() as tmp:
            koren = Path(tmp) / "Nemovitosti"
            nazev = unicodedata.normalize("NFD", "Novák – Vinohradská 12")
            (koren / nazev).mkdir(parents=True)
            _, nova = n.zalozit(koren, "Vinohradská 12", "Novák", "prodej")
            self.assertFalse(nova)
            rejstrik = json.loads((koren / n.REJSTRIK).read_text(encoding="utf-8"))
            self.assertEqual(len(rejstrik["nemovitosti"]), 1)

    def test_tecka_na_konci_se_odstrani(self):
        self.assertEqual(n.nazev_slozky("Hlavní 5.", "Malý"), "Malý – Hlavní 5")
