"""Testy pro casy.py. Spuštění: python3 -m unittest discover -s skills/asistentka/scripts"""

import unittest
from datetime import date

import casy


class TestCasy(unittest.TestCase):
    def test_velikonoce(self):
        self.assertEqual(casy.velikonocni_nedele(2026), date(2026, 4, 5))
        self.assertEqual(casy.velikonocni_nedele(2027), date(2027, 3, 28))

    def test_svatky(self):
        self.assertTrue(casy.je_svatek(date(2026, 12, 24)))
        self.assertTrue(casy.je_svatek(date(2027, 3, 26)))  # Velký pátek
        self.assertTrue(casy.je_svatek(date(2027, 3, 29)))  # Velikonoční pondělí
        self.assertFalse(casy.je_svatek(date(2026, 12, 14)))

    def test_pracovni_den(self):
        self.assertTrue(casy.je_pracovni_den(date(2026, 12, 14)))   # pondělí
        self.assertFalse(casy.je_pracovni_den(date(2026, 12, 13)))  # neděle
        self.assertFalse(casy.je_pracovni_den(date(2026, 12, 25)))

    def test_pracovni_dny_mezi(self):
        # čt 10. 12. → po 14. 12.: pá 11. a po 14.
        self.assertEqual(casy.pracovni_dny_mezi(date(2026, 12, 10), date(2026, 12, 14)), 2)
        # st 23. 12. → po 28. 12.: 24.–26. svátky, 27. neděle
        self.assertEqual(casy.pracovni_dny_mezi(date(2026, 12, 23), date(2026, 12, 28)), 1)
        self.assertEqual(casy.pracovni_dny_mezi(date(2026, 12, 14), date(2026, 12, 14)), 0)

    def test_cas_bez_posunu_je_praha(self):
        d = casy.cas("2026-12-14T09:00:00")
        self.assertEqual(d.utcoffset().total_seconds(), 3600)
        self.assertEqual(casy.cas("2026-07-01T09:00:00").utcoffset().total_seconds(), 7200)


if __name__ == "__main__":
    unittest.main()
