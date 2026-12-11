"""Testy pro terminy.py."""

import unittest
from datetime import date, datetime

import terminy

PRACOVNI = {d: ["09:00", "18:00"] for d in ("po", "ut", "st", "ct", "pa")}


def vstup(**zmeny):
    v = {
        "nyni": "2026-12-14T07:00:00+01:00",  # pondělí
        "nastaveni": {"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 10, "pocet_navrhu": 3},
        "mista": {},
        "dojezdy": {"vychozi|n1": 20, "n1|vychozi": 20},
        "udalosti": [],
        "poptavky": [{"id": "p1", "nemovitost_id": "n1"}],
    }
    v.update(zmeny)
    return v


class TestTerminy(unittest.TestCase):
    def test_prazdny_kalendar_tri_dny(self):
        n = terminy.navrhni(vstup())["navrhy"][0]
        zacatky = [m["zacatek"] for m in n["moznosti"]]
        self.assertEqual(
            zacatky,
            ["2026-12-14T09:30:00+01:00", "2026-12-15T09:30:00+01:00", "2026-12-16T09:30:00+01:00"],
        )  # 9:00 + 20 min dojezd z výchozího místa → nejbližší čtvrthodina 9:30
        self.assertEqual(n["moznosti"][0]["dojezd_navic_min"], 40)

    def test_navazuje_na_schuzku_poblize(self):
        v = vstup(
            udalosti=[{"zacatek": "2026-12-14T09:00:00+01:00", "konec": "2026-12-14T12:00:00+01:00", "misto_id": "x"}],
            dojezdy={"vychozi|n1": 20, "n1|vychozi": 20, "x|n1": 10, "n1|x": 10, "x|vychozi": 25, "vychozi|x": 25},
        )
        moznosti = terminy.navrhni(v)["navrhy"][0]["moznosti"]
        # 12:00 + 15 rezerva + 10 dojezd = 12:25 → 12:30; navíc jen 10 + 20 − 25 = 5 min
        self.assertEqual(moznosti[0]["zacatek"], "2026-12-14T12:30:00+01:00")
        self.assertEqual(moznosti[0]["dojezd_navic_min"], 5)
        konec_schuzky = datetime.fromisoformat("2026-12-14T12:00:00+01:00")
        for m in moznosti:
            z = datetime.fromisoformat(m["zacatek"])
            if z.date() == date(2026, 12, 14):
                self.assertGreaterEqual(z, konec_schuzky)

    def test_vice_zajemcu_po_sobe(self):
        v = vstup(
            poptavky=[{"id": "p1", "nemovitost_id": "n1"}, {"id": "p2", "nemovitost_id": "n1"}],
            dojezdy={},
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 10, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(
            [(s["poptavka_id"], s["zacatek"]) for s in m["sloty"]],
            [("p1", "2026-12-14T09:00:00+01:00"), ("p2", "2026-12-14T09:30:00+01:00")],
        )
        self.assertEqual(m["konec"], "2026-12-14T10:00:00+01:00")

    def test_predbezne_blokuji_dalsi_nemovitost(self):
        v = vstup(
            poptavky=[{"id": "p1", "nemovitost_id": "n1"}, {"id": "p2", "nemovitost_id": "n1"}, {"id": "p3", "nemovitost_id": "n2"}],
            dojezdy={},
            nastaveni={"pracovni_doba": {"po": ["09:00", "10:30"]}, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        r = terminy.navrhni(v)
        self.assertEqual(r["navrhy"][0]["nemovitost_id"], "n1")
        self.assertEqual(r["nevejde_se"], ["n2"])  # 10:00 + 15 min rezerva + 30 min > 10:30

    def test_predstih_dvou_hodin(self):
        v = vstup(nyni="2026-12-14T10:00:00+01:00", dojezdy={})
        self.assertEqual(terminy.navrhni(v)["navrhy"][0]["moznosti"][0]["zacatek"], "2026-12-14T12:00:00+01:00")

    def test_preskakuje_svatky_a_vikend(self):
        v = vstup(nyni="2026-12-23T19:00:00+01:00", dojezdy={})
        zacatky = [m["zacatek"][:10] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]]
        self.assertEqual(zacatky, ["2026-12-28", "2026-12-29", "2026-12-30"])

    def test_vicedenni_udalost_blokuje_vsechny_dny(self):
        v = vstup(
            udalosti=[{"zacatek": "2026-12-14T00:00:00+01:00", "konec": "2026-12-17T00:00:00+01:00", "misto_id": None}],
        )
        zacatky = [m["zacatek"] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]]
        self.assertEqual(
            zacatky,
            ["2026-12-17T09:30:00+01:00", "2026-12-18T09:30:00+01:00", "2026-12-21T09:30:00+01:00"],
        )

    def test_predstih_pres_zmenu_casu(self):
        # 28. 3. 2027 ve 2:00 se hodiny posouvají na 3:00; 00:30+01:00 + 2 h skutečného času = 03:30+02:00
        v = vstup(
            nyni="2027-03-28T00:30:00+01:00",
            nastaveni={
                "pracovni_doba": {"ne": ["00:00", "08:00"]},
                "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1,
            },
            dojezdy={},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(m["zacatek"], "2027-03-28T03:30:00+02:00")
        self.assertEqual(m["konec"], "2027-03-28T04:00:00+02:00")

    def test_po_zmene_casu_offset_plus_dva(self):
        v = vstup(nyni="2027-03-29T07:00:00+02:00")
        zacatky = [m["zacatek"] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]]
        self.assertEqual(
            zacatky,
            ["2027-03-30T09:30:00+02:00", "2027-03-31T09:30:00+02:00", "2027-04-01T09:30:00+02:00"],  # 29. 3. je Velikonoční pondělí
        )

    def test_termin_tesne_pred_udalosti(self):
        v = vstup(
            nyni="2027-03-29T07:00:00+02:00",
            udalosti=[{"zacatek": "2027-03-30T11:00:00+02:00", "konec": "2027-03-30T18:00:00+02:00", "misto_id": "x"}],
            dojezdy={"vychozi|n1": 20, "n1|vychozi": 20, "x|n1": 10, "n1|x": 10, "x|vychozi": 25, "vychozi|x": 25},
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        # po události už není místo; před ní stejný dojezd navíc (5) už od 9:30, vyhrává ale nejbližší
        # navazující 10:00 (konec 10:30 + 15 + 10 ≤ 11:00)
        self.assertEqual(m["zacatek"], "2027-03-30T10:00:00+02:00")
        self.assertEqual(m["dojezd_navic_min"], 5)

    def test_navazuje_na_udalost_na_stejnem_miste(self):
        v = vstup(
            udalosti=[{"zacatek": "2026-12-14T16:00:00+01:00", "konec": "2026-12-14T16:30:00+01:00", "misto_id": "n1"}],
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(m["dojezd_navic_min"], 0)
        self.assertEqual(m["zacatek"], "2026-12-14T15:15:00+01:00")  # ne 9:00

    def test_preference_dopoledne(self):
        v = vstup(
            poptavky=[{"id": "p1", "nemovitost_id": "n1", "preference": "dopoledne"}],
            udalosti=[{"zacatek": "2026-12-14T16:00:00+01:00", "konec": "2026-12-14T16:30:00+01:00", "misto_id": "n1"}],
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        # dopolední sloty nejblíž události v 16:00 (11:45 ještě začíná před polednem)
        self.assertEqual(m["zacatek"], "2026-12-14T11:45:00+01:00")

    def test_preference_odpoledne(self):
        v = vstup(
            poptavky=[{"id": "p1", "nemovitost_id": "n1", "preference": "odpoledne"}],
            dojezdy={},
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(m["zacatek"], "2026-12-14T12:00:00+01:00")

    def test_preference_je_mekka(self):
        v = vstup(
            poptavky=[{"id": "p1", "nemovitost_id": "n1", "preference": "dopoledne"}],
            dojezdy={},
            nastaveni={"pracovni_doba": {"po": ["13:00", "15:00"]}, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(m["zacatek"], "2026-12-14T13:00:00+01:00")

    def test_preference_skupiny_neshoda_se_ignoruje(self):
        v = vstup(
            poptavky=[
                {"id": "p1", "nemovitost_id": "n1", "preference": "odpoledne"},
                {"id": "p2", "nemovitost_id": "n1", "preference": "dopoledne"},
            ],
            dojezdy={},
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(m["zacatek"], "2026-12-14T09:00:00+01:00")

    def test_preference_skupiny_shoda(self):
        v = vstup(
            poptavky=[
                {"id": "p1", "nemovitost_id": "n1", "preference": "odpoledne"},
                {"id": "p2", "nemovitost_id": "n1", "preference": None},
            ],
            dojezdy={},
            nastaveni={"pracovni_doba": PRACOVNI, "delka_min": 30, "rezerva_min": 15, "dni_dopredu": 1, "pocet_navrhu": 1},
        )
        m = terminy.navrhni(v)["navrhy"][0]["moznosti"][0]
        self.assertEqual(m["zacatek"], "2026-12-14T12:00:00+01:00")

    def test_vice_poptavek_max_dva_navrhy(self):
        v = vstup(
            poptavky=[{"id": f"p{i}", "nemovitost_id": "n1"} for i in range(3)],
            dojezdy={},
        )
        self.assertEqual(len(terminy.navrhni(v)["navrhy"][0]["moznosti"]), 2)

    def test_dve_poptavky_stale_tri_navrhy(self):
        v = vstup(poptavky=[{"id": "p1", "nemovitost_id": "n1"}, {"id": "p2", "nemovitost_id": "n1"}], dojezdy={})
        self.assertEqual(len(terminy.navrhni(v)["navrhy"][0]["moznosti"]), 3)

    def test_okno_vylouci_zitrek(self):
        v = vstup(
            nyni="2026-12-10T19:00:00+01:00",  # čtvrtek večer
            dojezdy={},
            poptavky=[{"id": "p1", "nemovitost_id": "n1", "od": "2026-12-14", "do": "2026-12-18"}],
        )
        zacatky = [m["zacatek"][:10] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]]
        self.assertEqual(zacatky, ["2026-12-14", "2026-12-15", "2026-12-16"])

    def test_okno_je_vcetne_a_orezava_konec(self):
        v = vstup(
            nyni="2026-12-10T19:00:00+01:00",
            dojezdy={},
            poptavky=[{"id": "p1", "nemovitost_id": "n1", "od": "2026-12-17", "do": "2026-12-18"}],
        )
        zacatky = [m["zacatek"][:10] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]]
        self.assertEqual(zacatky, ["2026-12-17", "2026-12-18"])

    def test_okno_bez_volneho_dne_nevejde_se(self):
        v = vstup(
            nyni="2026-12-10T19:00:00+01:00",
            poptavky=[{"id": "p1", "nemovitost_id": "n1", "od": "2026-12-12", "do": "2026-12-13"}],  # víkend
        )
        r = terminy.navrhni(v)
        self.assertEqual(r["navrhy"], [])
        self.assertEqual(r["nevejde_se"], ["n1"])

    def test_okno_mimo_horizont_nevejde_se(self):
        v = vstup(poptavky=[{"id": "p1", "nemovitost_id": "n1", "od": "2027-03-01", "do": None}])
        self.assertEqual(terminy.navrhni(v)["nevejde_se"], ["n1"])

    def test_okno_skupiny_je_pruniku(self):
        v = vstup(
            nyni="2026-12-10T19:00:00+01:00",
            dojezdy={},
            poptavky=[
                {"id": "p1", "nemovitost_id": "n1", "od": "2026-12-14", "do": "2026-12-18"},
                {"id": "p2", "nemovitost_id": "n1", "od": "2026-12-16"},
                {"id": "p3", "nemovitost_id": "n1"},
            ],
        )
        zacatky = {m["zacatek"][:10] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]}
        self.assertTrue(zacatky <= {"2026-12-16", "2026-12-17", "2026-12-18"} and zacatky)

    def test_prazdny_pruniku_oken_nevejde_se(self):
        v = vstup(poptavky=[
            {"id": "p1", "nemovitost_id": "n1", "od": "2026-12-14", "do": "2026-12-15"},
            {"id": "p2", "nemovitost_id": "n1", "od": "2026-12-17"},
        ])
        self.assertEqual(terminy.navrhni(v)["nevejde_se"], ["n1"])

    def test_bez_okna_beze_zmeny(self):
        v = vstup(nyni="2026-12-10T19:00:00+01:00", dojezdy={}, poptavky=[{"id": "p1", "nemovitost_id": "n1", "od": None, "do": None}])
        zacatky = [m["zacatek"][:10] for m in terminy.navrhni(v)["navrhy"][0]["moznosti"]]
        self.assertEqual(zacatky, ["2026-12-11", "2026-12-14", "2026-12-15"])

    def test_bez_poptavek(self):
        self.assertEqual(terminy.navrhni(vstup(poptavky=[])), {"navrhy": [], "nevejde_se": []})


if __name__ == "__main__":
    unittest.main()
