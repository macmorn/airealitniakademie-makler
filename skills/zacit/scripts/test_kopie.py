"""Testy pro kopie.py. Spuštění: python3 -m unittest discover -s skills/zacit/scripts"""

import tempfile
import unittest
from pathlib import Path

import kopie


class TestKopie(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.koren = Path(self._tmp.name)
        self.slozka = self.koren / "Novák – Vinohradská 12"
        self.slozka.mkdir()
        (self.koren / "nemovitosti.json").write_text("{}", encoding="utf-8")
        (self.slozka / "nemovitost.md").write_text("# Vinohradská 12", encoding="utf-8")
        (self.slozka / "oceneni.md").write_text("staré", encoding="utf-8")
        kopie.zapamatovat(self.koren)

    def tearDown(self):
        self._tmp.cleanup()

    def test_bez_zmen_nic(self):
        self.assertEqual(kopie.zmeny(self.koren), {"nove": [], "zmenene": [], "smazane": []})

    def test_nove_zmenene_smazane(self):
        (self.slozka / "oceneni.md").write_text("nové", encoding="utf-8")
        (self.slozka / "nabidka").mkdir()
        (self.slozka / "nabidka" / "oceneni.pdf").write_bytes(b"%PDF-1.7")
        (self.slozka / "nemovitost.md").unlink()
        z = kopie.zmeny(self.koren)
        self.assertEqual(z["nove"], ["Novák – Vinohradská 12/nabidka/oceneni.pdf"])
        self.assertEqual(z["zmenene"], ["Novák – Vinohradská 12/oceneni.md"])
        self.assertEqual(z["smazane"], ["Novák – Vinohradská 12/nemovitost.md"])

    def test_pracovni_soubory_asistentky_vynecha(self):
        (self.koren / ".asistentka").mkdir()
        (self.koren / ".asistentka" / "beh.json").write_text("{}", encoding="utf-8")
        self.assertEqual(kopie.zmeny(self.koren)["nove"], [])

    def test_bez_zapamatovani_kod_2(self):
        (self.koren / kopie.STAV).unlink()
        self.assertEqual(kopie.main(["--koren", str(self.koren), "zmeny"]), 2)


if __name__ == "__main__":
    unittest.main()
