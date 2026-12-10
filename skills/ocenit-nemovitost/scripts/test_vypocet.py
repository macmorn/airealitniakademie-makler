"""Testy pro vypocet.py. Spuštění: python3 -m unittest discover -s skills/ocenit-nemovitost/scripts"""

import json
import os
import unittest
from decimal import Decimal

import vypocet

PRUZKUM = os.path.join(os.path.dirname(__file__), "..", "..", "pruzkum-trhu", "assets", "priklad.json")


def srovnani(id_, cena, korekce=(), baze="asking", vaha=1):
    return {
        "id": id_,
        "price_basis": baze,
        "price_czk": cena,
        "source": "test",
        "weight": vaha,
        "adjustments": [
            {"label": f"k{i}", "amount_czk": k, "reason": "test", "evidence": "test"} for i, k in enumerate(korekce)
        ],
    }


class TestSrovnavaci(unittest.TestCase):
    def test_korekce_a_vazeny_median(self):
        v = vypocet.calculate(
            {
                "comparative": [
                    srovnani("a", Decimal(6000000), [Decimal(200000)]),
                    srovnani("b", Decimal(7000000), [Decimal(-300000)]),
                    srovnani("c", Decimal(6500000)),
                ]
            }
        )["comparative"]["asking"]
        self.assertEqual(v["count"], 3)
        self.assertEqual(v["minimum_czk"], 6200000)
        self.assertEqual(v["maximum_czk"], 6700000)
        self.assertEqual(v["weighted_median_czk"], 6500000)

    def test_nabidky_a_prodeje_zvlast(self):
        v = vypocet.calculate(
            {"comparative": [srovnani("a", Decimal(6000000)), srovnani("b", Decimal(5800000), baze="sale")]}
        )["comparative"]
        self.assertEqual(set(v), {"asking", "sale"})

    def test_duplicitni_id_je_chyba(self):
        with self.assertRaises(ValueError):
            vypocet.calculate({"comparative": [srovnani("a", Decimal(1)), srovnani("a", Decimal(2))]})


class TestVynosova(unittest.TestCase):
    def test_kapitalizace(self):
        v = vypocet.calculate(
            {
                "income": {
                    "scheduled_rent_czk": Decimal(300000),
                    "vacancy_rate": Decimal("0.05"),
                    "other_income_czk": Decimal(0),
                    "annual_opex_czk": Decimal(45000),
                    "cap_rates": [Decimal("0.05")],
                }
            }
        )["income"]
        self.assertIn("240000", json.dumps(v, default=str))


class TestKostra(unittest.TestCase):
    def test_kostra_z_prikladu(self):
        with open(PRUZKUM, encoding="utf-8") as f:
            kostra = vypocet.kostra_z_pruzkumu(json.load(f))
        ids = [z["id"] for z in kostra["comparative"]]
        self.assertEqual(ids, ["P1", "P2", "P3", "P4", "P5"])  # P6 vyřazen, R1 je pronájem
        p2 = kostra["comparative"][1]
        self.assertEqual(p2["price_basis"], "asking")
        self.assertAlmostEqual(p2["adjustments"][0]["amount_czk"], 3.2 * 6490000 / 51, places=0)
        dec = json.loads(json.dumps(kostra), parse_float=Decimal, parse_int=Decimal)
        self.assertEqual(vypocet.calculate(dec)["comparative"]["asking"]["count"], 5)

    def test_jiny_typ_plochy_se_vynecha(self):
        pruzkum = {
            "subjekt": {"plocha_m2": 50, "typ_plochy": "uzitna"},
            "inzeraty": [
                {
                    "id": "a",
                    "druh": "prodej",
                    "cenova_baze": "nabidka",
                    "zarazeno": True,
                    "cena_kc": 5e6,
                    "plocha_m2": 50,
                    "typ_plochy": "celkova",
                }
            ],
        }
        with self.assertRaises(ValueError):
            vypocet.kostra_z_pruzkumu(pruzkum)


if __name__ == "__main__":
    unittest.main()
