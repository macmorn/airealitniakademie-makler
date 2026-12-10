"""Testy pro kontrola.py. Spuštění: python3 -m unittest discover -s skills/nabidka-pro-prodavajici/scripts"""

import io
import json
import os
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stdout

import kontrola

ZAKLAD = {
    "jednotka": {"nazev": "Byt", "rozpeti": [7500000, 7800000], "stred": 7670000, "nabidka": 7790000},
    "provize": {"sazba_pct": 4.0, "dph_pct": 21, "zaklad_cena": 7790000, "uvedeno_celkem": 377036},
}


def spust(data):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(data, f)
    kontrola._results.clear()
    vystup = io.StringIO()
    try:
        with redirect_stdout(vystup), unittest.mock.patch("sys.argv", ["kontrola.py", f.name]):
            try:
                kontrola.main()
                kod = 0
            except SystemExit as e:
                kod = e.code or 0
    finally:
        os.unlink(f.name)
    return kod, vystup.getvalue()


class TestKontrola(unittest.TestCase):
    def test_sedi(self):
        kod, text = spust(ZAKLAD)
        self.assertEqual(kod, 0)
        self.assertIn("0 chyb", text)

    def test_spatna_provize_je_chyba(self):
        data = json.loads(json.dumps(ZAKLAD))
        data["provize"]["uvedeno_celkem"] = 300000
        kod, text = spust(data)
        self.assertEqual(kod, 1)
        self.assertIn("CHYBA", text)

    def test_stred_mimo_rozpeti_je_chyba(self):
        data = json.loads(json.dumps(ZAKLAD))
        data["jednotka"]["stred"] = 9000000
        kod, _ = spust(data)
        self.assertEqual(kod, 1)


if __name__ == "__main__":
    unittest.main()
