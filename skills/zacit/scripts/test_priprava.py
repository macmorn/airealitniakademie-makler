"""Testy pro priprava.py. Spuštění: python3 -m unittest discover -s skills/zacit/scripts"""

import io
import json
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stdout
from pathlib import Path

import priprava as p


class TestPriprava(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.koren = Path(self._tmp.name) / "Nemovitosti"

    def tearDown(self):
        self._tmp.cleanup()

    def spust(self, prikaz, chybi_moduly=()):
        def funguje(modul):
            return modul not in chybi_moduly

        vystup = io.StringIO()
        with (
            unittest.mock.patch.object(p, "modul_funguje", side_effect=funguje),
            unittest.mock.patch.object(p.pdf, "dostupne", return_value=[] if "pdf" in chybi_moduly else ["x"]),
            unittest.mock.patch.object(
                p, "instalovat", return_value={"nainstalovano": [], "selhalo": {"x": "bez sítě"}}
            ),
            redirect_stdout(vystup),
        ):
            kod = p.main(["--koren", str(self.koren), prikaz])
        return kod, json.loads(vystup.getvalue())

    def test_nic_nechybi_ulozi_hotovo(self):
        _, v = self.spust("zkontrolovat")
        self.assertTrue(v["hotovo"])
        self.assertEqual(v["chybi"], [])
        self.assertIn("spoustec", v)
        self.assertTrue((self.koren / p.ZAZNAM).exists())

    def test_neco_chybi_kontrola_neulozi(self):
        _, v = self.spust("zkontrolovat", chybi_moduly=("matplotlib",))
        self.assertFalse(v["hotovo"])
        self.assertEqual(v["chybi"], ["matplotlib"])
        self.assertFalse((self.koren / p.ZAZNAM).exists())

    def test_neuspesna_instalace_zapise_omezeni(self):
        _, v = self.spust("instalovat", chybi_moduly=("pdf", "openpyxl"))
        self.assertTrue(v["hotovo"])
        self.assertIn("náborová nabídka a investiční analýza jako HTML místo PDF", v["omezeni"])
        self.assertIn("investiční analýza bez XLSX", v["omezeni"])
        ulozeno = json.loads((self.koren / p.ZAZNAM).read_text(encoding="utf-8"))
        self.assertEqual(ulozeno["selhalo"], {"x": "bez sítě"})

    def test_odmitnuti_se_zapamatuje(self):
        _, v = self.spust("odmitnout", chybi_moduly=("pdf",))
        self.assertTrue(v["odmitnuto"])
        self.assertTrue((self.koren / p.ZAZNAM).exists())


class TestSkutecnaKontrola(unittest.TestCase):
    def test_bezi_bez_vyjimky(self):
        stav = p.zkontrolovat()
        self.assertIn("chybi", stav)
        self.assertTrue(stav["python_ok"])


if __name__ == "__main__":
    unittest.main()
