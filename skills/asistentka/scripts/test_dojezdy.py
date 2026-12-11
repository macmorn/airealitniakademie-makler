"""Testy pro dojezdy.py (bez sítě: volání API se podvrhuje)."""

import unittest
import unittest.mock
from pathlib import Path

import dojezdy

VINOHRADSKA = {"lat": 50.07859, "lon": 14.43450}
VACLAVAK = {"lat": 50.08130, "lon": 14.42800}
BRNO = {"lat": 49.19500, "lon": 16.60800}

RUIAN_ODPOVED = {
    "candidates": [
        {
            "address": "Vinohradská 1409/12, Vinohrady, 12000 Praha 2",
            "location": {"x": 14.434504870640046, "y": 50.07858983085535},
            "score": 100,
        }
    ]
}


class TestDojezdy(unittest.TestCase):
    def test_vzdalenost(self):
        self.assertAlmostEqual(dojezdy.vzdalenost_km(VINOHRADSKA, VACLAVAK), 0.55, delta=0.05)

    def test_odhad_kratky(self):
        self.assertEqual(dojezdy.odhad_minut(VINOHRADSKA, VACLAVAK, "auto"), 10)
        self.assertEqual(dojezdy.odhad_minut(VINOHRADSKA, VACLAVAK, "mhd"), 15)

    def test_odhad_stejne_misto(self):
        self.assertEqual(dojezdy.odhad_minut(VINOHRADSKA, VINOHRADSKA), 0)

    def test_odhad_dlouhy(self):
        m = dojezdy.odhad_minut(VINOHRADSKA, BRNO, "auto")
        self.assertTrue(220 <= m <= 260, m)
        self.assertEqual(m % 5, 0)

    def test_geokoduj(self):
        with unittest.mock.patch.object(dojezdy, "_stahni_json", return_value=RUIAN_ODPOVED) as s:
            v = dojezdy.geokoduj("Vinohradská 12, Praha 2")
        self.assertAlmostEqual(v["lat"], 50.0786, places=3)
        self.assertAlmostEqual(v["lon"], 14.4345, places=3)
        self.assertIn("1409/12", v["adresa_ruian"])
        self.assertIn("SingleLine=Vinohradsk", s.call_args[0][0])

    def test_geokoduj_nejiste(self):
        slabe = {"candidates": [dict(RUIAN_ODPOVED["candidates"][0], score=70)]}
        with unittest.mock.patch.object(dojezdy, "_stahni_json", return_value=slabe):
            self.assertIsNone(dojezdy.geokoduj("Někde 1"))

    def test_geokoduj_nejednoznacne(self):
        c = RUIAN_ODPOVED["candidates"][0]
        dva = {"candidates": [c, dict(c, address="Vinohradská 1500/12, Praha 3, 13000")]}
        with unittest.mock.patch.object(dojezdy, "_stahni_json", return_value=dva):
            self.assertIsNone(dojezdy.geokoduj("Vinohradská 12"))

    def test_geokoduj_stejna_adresa_vicekrat(self):
        c = RUIAN_ODPOVED["candidates"][0]
        with unittest.mock.patch.object(dojezdy, "_stahni_json", return_value={"candidates": [c, dict(c)]}):
            self.assertIsNotNone(dojezdy.geokoduj("Vinohradská 12"))

    def test_trasa_mapy(self):
        with unittest.mock.patch.object(dojezdy, "_stahni_json", return_value={"duration": 1260, "length": 9000}) as s:
            self.assertEqual(dojezdy.trasa_mapy(VINOHRADSKA, BRNO, "KLIC"), 25)
        self.assertIn("apikey=KLIC", s.call_args[0][0])
        self.assertIn("start=14.4345%2C50.07859", s.call_args[0][0])

    def test_matice_bez_klice(self):
        m = dojezdy.matice({"vychozi": VINOHRADSKA, "n1": VACLAVAK, "n2": BRNO})
        self.assertEqual(len(m), 6)
        self.assertEqual(m["vychozi|n1"], 10)

    def test_matice_s_klicem_a_chybou_api(self):
        with unittest.mock.patch.object(dojezdy, "trasa_mapy", side_effect=OSError("síť")):
            m = dojezdy.matice({"a": VINOHRADSKA, "b": VACLAVAK}, klic="K")
        self.assertEqual(m["a|b"], 10)  # spadne na odhad

    def test_matice_po_prvni_chybe_uz_api_nevola(self):
        with unittest.mock.patch.object(dojezdy, "trasa_mapy", side_effect=OSError("síť")) as t:
            m = dojezdy.matice({"a": VINOHRADSKA, "b": VACLAVAK, "c": BRNO}, klic="K")
        self.assertEqual(t.call_count, 1)
        self.assertEqual(len(m), 6)

    def test_main_matice_hlasi_odhad_na_stderr(self):
        import contextlib
        import io
        import json
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump({"a": VINOHRADSKA, "b": VACLAVAK}, f)
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.object(dojezdy, "trasa_mapy", side_effect=OSError("síť")), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            dojezdy.main(["matice", "--mista", f.name, "--klic-mapy", "K"])
        self.assertIn("Mapy.com nedostupné, dojezdy jsou odhad", err.getvalue())
        self.assertEqual(json.loads(out.getvalue())["a|b"], 10)

    def test_main_matice_bez_chyby_ticho(self):
        import contextlib
        import io
        import json
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump({"a": VINOHRADSKA, "b": VACLAVAK}, f)
        err = io.StringIO()
        with unittest.mock.patch.object(dojezdy, "trasa_mapy", return_value=20), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            dojezdy.main(["matice", "--mista", f.name, "--klic-mapy", "K"])
        self.assertEqual(err.getvalue(), "")

    def test_matice_s_klicem(self):
        with unittest.mock.patch.object(dojezdy, "trasa_mapy", return_value=20):
            m = dojezdy.matice({"a": VINOHRADSKA, "b": VACLAVAK}, klic="K")
        self.assertEqual(m["a|b"], 25)  # trasa + 5 min parkování

    def test_ssl_kontext_doplni_systemove_ca(self):
        ctx = unittest.mock.MagicMock()
        ctx.cert_store_stats.return_value = {"x509_ca": 0}
        with unittest.mock.patch.object(dojezdy.ssl, "create_default_context", return_value=ctx), \
                unittest.mock.patch.object(dojezdy.Path, "exists", return_value=True):
            self.assertIs(dojezdy._ssl_kontext(), ctx)
        ctx.load_verify_locations.assert_called_once_with("/etc/ssl/cert.pem")

    def test_ssl_kontext_necha_existujici_ca(self):
        ctx = unittest.mock.MagicMock()
        ctx.cert_store_stats.return_value = {"x509_ca": 150}
        with unittest.mock.patch.object(dojezdy.ssl, "create_default_context", return_value=ctx):
            dojezdy._ssl_kontext()
        ctx.load_verify_locations.assert_not_called()

    def test_main_geokoduj_chyba_site(self):
        import contextlib
        import io
        import json

        buf = io.StringIO()
        with unittest.mock.patch.object(dojezdy, "_stahni_json", side_effect=OSError("síť")), \
                contextlib.redirect_stdout(buf):
            návrat = dojezdy.main(["geokoduj", "X"])
        self.assertEqual(návrat, 2)
        vystup = json.loads(buf.getvalue())
        self.assertIn("chyba", vystup)
        self.assertIn("SingleLine=X", vystup["url"])

    def test_main_geokoduj_z_ulozene_odpovedi(self):
        import contextlib
        import io
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            soubor = Path(tmp) / "ruian.json"
            soubor.write_text(json.dumps(RUIAN_ODPOVED), encoding="utf-8")
            buf = io.StringIO()
            with unittest.mock.patch.object(dojezdy, "_stahni_json", side_effect=AssertionError("bez sítě")), \
                    contextlib.redirect_stdout(buf):
                návrat = dojezdy.main(["geokoduj", "Vinohradská 12, Praha 2", "--odpoved", str(soubor)])
        self.assertEqual(návrat, 0)
        self.assertIn("1409/12", json.loads(buf.getvalue())["adresa_ruian"])


if __name__ == "__main__":
    unittest.main()
