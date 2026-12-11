"""Testy pro pdf.py. Spuštění: python3 -m unittest discover -s skills/zacit/scripts"""

import tempfile
import unittest
import unittest.mock
from pathlib import Path

import pdf


class TestPdf(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.html = Path(self._tmp.name) / "a.html"
        self.html.write_text("<html><body><h1>Příliš žluťoučký kůň</h1></body></html>", encoding="utf-8")
        self.out = Path(self._tmp.name) / "a.pdf"

    def tearDown(self):
        self._tmp.cleanup()

    def test_vezme_prvni_funkcni_a_dalsi_nezkousi(self):
        druhy, treti = unittest.mock.Mock(), unittest.mock.Mock()
        zpusoby = (("a", unittest.mock.Mock(side_effect=ImportError("chybí"))), ("b", druhy), ("c", treti))
        with unittest.mock.patch.object(pdf, "ZPUSOBY", zpusoby):
            self.assertEqual(pdf.html_na_pdf(self.html, self.out), "b")
        druhy.assert_called_once()
        treti.assert_not_called()

    def test_nic_nefunguje_vypise_vsechny_duvody(self):
        zpusoby = (("a", unittest.mock.Mock(side_effect=ImportError("chybí a"))),
                   ("b", unittest.mock.Mock(side_effect=OSError())))
        with unittest.mock.patch.object(pdf, "ZPUSOBY", zpusoby), self.assertRaises(RuntimeError) as e:
            pdf.html_na_pdf(self.html, self.out)
        self.assertIn("a: chybí a", str(e.exception))
        self.assertIn("b: OSError", str(e.exception))

    def test_bez_vstupu_kod_2(self):
        self.assertEqual(pdf.main([str(self.html.with_name("neni.html")), str(self.out)]), 2)

    def test_skutecny_tisk_kdyz_je_cim(self):
        if not pdf.dostupne():
            self.skipTest("v tomto prostředí není čím tisknout PDF")
        pdf.html_na_pdf(self.html, self.out)
        self.assertTrue(self.out.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
