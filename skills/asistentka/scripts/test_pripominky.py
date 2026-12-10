"""Testy pro pripominky.py."""

import unittest

import pripominky as p

NYNI = "2026-12-14T07:00:00+01:00"  # pondělí


def spocitej(**data):
    return p.spocitej({"nyni": NYNI, **data})


def typy(vysledek):
    return [(r["typ"], r["objekt_id"], r["navrh"]) for r in vysledek]


class TestPripominky(unittest.TestCase):
    def test_makler_neodpovedel_po_dvou_pracovnich_dnech(self):
        v = [{"id": "t1", "posledni_prichozi": "2026-12-10T09:00:00+01:00", "posledni_odchozi": "2026-12-09T09:00:00+01:00"}]
        self.assertEqual(typy(spocitej(vlakna=v)), [("makler_neodpovedel", "t1", "odpovedet")])

    def test_makler_jeste_ma_cas(self):
        v = [{"id": "t1", "posledni_prichozi": "2026-12-11T09:00:00+01:00", "posledni_odchozi": None}]
        self.assertEqual(spocitej(vlakna=v), [])

    def test_klient_neodpovedel(self):
        v = [{"id": "t2", "posledni_prichozi": "2026-12-01T09:00:00+01:00", "posledni_odchozi": "2026-12-08T09:00:00+01:00", "ceka_na_klienta": True}]
        self.assertEqual(typy(spocitej(vlakna=v)), [("klient_neodpovedel", "t2", "koncept_pripominky")])

    def test_klient_neodpovedel_jen_kdyz_se_ceka(self):
        v = [{"id": "t2", "posledni_prichozi": None, "posledni_odchozi": "2026-12-01T09:00:00+01:00", "ceka_na_klienta": False}]
        self.assertEqual(spocitej(vlakna=v), [])

    def test_ukoly(self):
        u = [
            {"id": "u1", "termin": "2026-12-11", "stav": "otevreny"},
            {"id": "u2", "termin": "2026-12-14", "stav": "otevreny"},
            {"id": "u3", "termin": "2026-12-15", "stav": "pripraveno"},
            {"id": "u4", "termin": "2026-12-01", "stav": "hotovo"},
            {"id": "u5", "termin": None, "stav": "otevreny"},
        ]
        self.assertEqual(
            typy(spocitej(ukoly=u)),
            [("ukol_dnes", "u2", "vyridit"), ("ukol_po_terminu", "u1", "vyridit"), ("ukol_zitra", "u3", "pripravit")],
        )

    def test_ukol_zitra_je_pristi_pracovni_den(self):
        patek = "2026-12-11T07:00:00+01:00"
        u = [
            {"id": "pondeli", "termin": "2026-12-14", "stav": "otevreny"},
            {"id": "sobota", "termin": "2026-12-12", "stav": "otevreny"},
        ]
        vysl = p.spocitej({"nyni": patek, "ukoly": u})
        self.assertEqual(typy(vysl), [("ukol_zitra", "pondeli", "pripravit")])

    def test_zakazka_stoji(self):
        n = [
            {"id": "n1", "faze": "inzerce", "posledni_aktivita": "2026-11-29T10:00:00+01:00"},
            {"id": "n2", "faze": "priprava", "posledni_aktivita": "2026-11-20T10:00:00+01:00"},
            {"id": "n3", "faze": "uzavreno", "posledni_aktivita": "2026-01-01T10:00:00+01:00"},
            {"id": "n4", "faze": "inzerce", "posledni_aktivita": "2026-12-10T10:00:00+01:00"},
        ]
        self.assertEqual(
            typy(spocitej(nemovitosti=n)),
            [("zakazka_stoji", "n1", "podklad_cena"), ("zakazka_stoji", "n2", "zkontrolovat")],
        )

    def test_predbezna_vyprsela(self):
        pr = [{"id": "p1", "stav": "predbezne", "konec": "2026-12-16T10:00:00+01:00", "platnost_do": "2026-12-13T20:00:00+01:00"}]
        self.assertEqual(typy(spocitej(prohlidky=pr)), [("predbezna_vyprsela", "p1", "uvolnit")])

    def test_zpetna_vazba(self):
        pr = [
            {"id": "p1", "stav": "potvrzeno", "konec": "2026-12-12T17:00:00+01:00", "zpetna_vazba": ""},
            {"id": "p2", "stav": "probehlo", "konec": "2026-12-05T17:00:00+01:00", "zpetna_vazba": None},
            {"id": "p3", "stav": "probehlo", "konec": "2026-12-05T17:00:00+01:00", "zpetna_vazba": "líbilo se"},
            {"id": "p4", "stav": "potvrzeno", "konec": "2026-12-14T06:30:00+01:00", "zpetna_vazba": ""},
        ]
        self.assertEqual(
            typy(spocitej(prohlidky=pr)),
            [("chybi_zpetna_vazba", "p2", "shrnuti_vlastnikovi"), ("chybi_zpetna_vazba", "p1", "dotaz_zajemci")],
        )

    def test_vlastni_limity(self):
        v = [{"id": "t1", "posledni_prichozi": "2026-12-11T09:00:00+01:00", "posledni_odchozi": None}]
        self.assertEqual(len(spocitej(vlakna=v, limity={"makler_neodpovedel_pd": 1})), 1)


if __name__ == "__main__":
    unittest.main()
