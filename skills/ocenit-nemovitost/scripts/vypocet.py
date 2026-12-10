#!/usr/bin/env python3
"""Compute supplied valuation inputs; never fetch data or invent assumptions."""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

D = Decimal


def number(value, name, *, minimum=None, maximum=None, strict_min=False, strict_max=False):
    if value is None or isinstance(value, bool):
        raise ValueError(f"{name}: očekáváno konečné číslo")
    try:
        result = D(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{name}: očekáváno konečné číslo") from None
    if not result.is_finite():
        raise ValueError(f"{name}: číslo musí být konečné")
    if minimum is not None and (result < minimum or (strict_min and result == minimum)):
        raise ValueError(f"{name}: hodnota je příliš nízká")
    if maximum is not None and (result > maximum or (strict_max and result == maximum)):
        raise ValueError(f"{name}: hodnota je příliš vysoká")
    return result


def nonnegative(obj, key):
    return number(obj[key], key, minimum=D(0))


def text_field(obj, key):
    value = obj[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: očekáván neprázdný text")
    return value.strip()


def mapping(obj, name):
    if not isinstance(obj, dict):
        raise ValueError(f"{name}: očekáván objekt")
    return obj


def array(value, name, *, allow_empty=False):
    if not isinstance(value, list) or (not allow_empty and not value):
        raise ValueError(f"{name}: očekáván seznam" + ("" if allow_empty else " alespoň jedné položky"))
    return value


def money(value):
    return float(value.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def weighted_median(pairs):
    pairs = sorted(pairs)
    halfway = sum(w for _, w in pairs) / D(2)
    cumulative = D(0)
    for index, (value, weight) in enumerate(pairs):
        cumulative += weight
        if cumulative == halfway and index + 1 < len(pairs):
            return (value + pairs[index + 1][0]) / D(2)
        if cumulative >= halfway:
            return value
    raise ValueError("Nelze určit medián")


def comparative(records):
    array(records, "comparative")
    seen, duplicates = set(), set()
    groups = {"asking": [], "sale": []}
    for record in records:
        mapping(record, "comparative item")
        identity = text_field(record, "id")
        if identity in seen:
            raise ValueError(f"Duplicitní id: {identity}")
        seen.add(identity)
        if record.get("duplicate_group") is not None:
            duplicate = text_field(record, "duplicate_group")
            if duplicate in duplicates:
                raise ValueError(f"Opakovaná duplicate_group: {duplicate}")
            duplicates.add(duplicate)
        basis = record["price_basis"]
        if basis not in groups:
            raise ValueError("price_basis musí být asking nebo sale")
        source = text_field(record, "source")
        price = number(record["price_czk"], "price_czk", minimum=D(0), strict_min=True)
        weight = number(record["weight"], "weight", minimum=D(0), strict_min=True)
        total, gross = D(0), D(0)
        adjustments = []
        for adj in array(record["adjustments"], "adjustments", allow_empty=True):
            mapping(adj, "adjustment")
            label = text_field(adj, "label")
            reason, evidence = text_field(adj, "reason"), text_field(adj, "evidence")
            amount = number(adj["amount_czk"], "amount_czk")
            total += amount
            gross += abs(amount)
            adjustments.append({"label": label, "amount_czk": money(amount), "reason": reason, "evidence": evidence})
        adjusted = price + total
        if adjusted <= 0:
            raise ValueError(f"{identity}: upravená cena musí být kladná")
        groups[basis].append(
            {
                "id": identity,
                "source": source,
                "price_czk": price,
                "adjustments": adjustments,
                "adjustment_total_czk": total,
                "gross_adjustment_ratio": gross / price,
                "adjusted_price_czk": adjusted,
                "weight": weight,
            }
        )
    result = {}
    for basis, items in groups.items():
        if not items:
            continue
        pairs = [(x["adjusted_price_czk"], x["weight"]) for x in items]
        weight_sum = sum(w for _, w in pairs)
        mean = sum(v * w for v, w in pairs) / weight_sum
        result[basis] = {
            "count": len(items),
            "minimum_czk": money(min(v for v, _ in pairs)),
            "maximum_czk": money(max(v for v, _ in pairs)),
            "weighted_median_czk": money(weighted_median(pairs)),
            "weighted_mean_czk": money(mean),
            "records": [],
        }
        for item in items:
            result[basis]["records"].append(
                {
                    **item,
                    "price_czk": money(item["price_czk"]),
                    "adjustment_total_czk": money(item["adjustment_total_czk"]),
                    "adjusted_price_czk": money(item["adjusted_price_czk"]),
                    "gross_adjustment_ratio": float(item["gross_adjustment_ratio"]),
                    "weight": float(item["weight"]),
                    "normalized_weight": float(item["weight"] / weight_sum),
                }
            )
    return result


def income(obj):
    mapping(obj, "income")
    rent = nonnegative(obj, "scheduled_rent_czk")
    vacancy = number(obj["vacancy_rate"], "vacancy_rate", minimum=D(0), maximum=D(1))
    other, costs = nonnegative(obj, "other_income_czk"), nonnegative(obj, "annual_opex_czk")
    effective = rent * (1 - vacancy) + other
    noi = effective - costs
    if noi <= 0:
        raise ValueError("income: přímá kapitalizace vyžaduje kladné stabilizované NOI")
    values = []
    for item in array(obj["cap_rates"], "cap_rates"):
        rate = number(item, "cap_rate", minimum=D(0), maximum=D(1), strict_min=True)
        values.append({"cap_rate": float(rate), "value_czk": money(noi / rate)})
    return {"effective_income_czk": money(effective), "noi_czk": money(noi), "capitalization_scenarios": values}


def dcf(obj):
    mapping(obj, "dcf")
    flows = [number(v, "cashflow") for v in array(obj["cashflows_czk"], "cashflows_czk")]
    rate = number(obj["discount_rate"], "discount_rate", minimum=D(0))
    selling = number(obj["selling_cost_rate"], "selling_cost_rate", minimum=D(0), maximum=D(1), strict_max=True)
    sale_present = "terminal_sale_czk" in obj
    noi_present = "terminal_noi_czk" in obj or "terminal_cap_rate" in obj
    if sale_present == noi_present:
        raise ValueError("dcf: zadat právě terminal_sale_czk, nebo terminal_noi_czk + terminal_cap_rate")
    if sale_present:
        terminal = nonnegative(obj, "terminal_sale_czk")
    else:
        terminal_noi = number(obj["terminal_noi_czk"], "terminal_noi_czk", minimum=D(0), strict_min=True)
        cap = number(obj["terminal_cap_rate"], "terminal_cap_rate", minimum=D(0), maximum=D(1), strict_min=True)
        terminal = terminal_noi / cap
    discounted = [flow / (1 + rate) ** year for year, flow in enumerate(flows, start=1)]
    terminal_net = terminal * (1 - selling)
    terminal_pv = terminal_net / (1 + rate) ** len(flows)
    return {
        "years": len(flows),
        "pv_cashflows_czk": [money(v) for v in discounted],
        "terminal_gross_czk": money(terminal),
        "terminal_net_czk": money(terminal_net),
        "terminal_pv_czk": money(terminal_pv),
        "value_czk": money(sum(discounted) + terminal_pv),
    }


def cost(obj):
    mapping(obj, "cost")
    land, replacement = nonnegative(obj, "land_value_czk"), nonnegative(obj, "replacement_cost_czk")
    depreciation = sum(
        nonnegative(obj, name)
        for name in ["physical_depreciation_czk", "functional_obsolescence_czk", "external_obsolescence_czk"]
    )
    if depreciation > replacement:
        raise ValueError("cost: znehodnocení převyšuje náklady náhradní stavby")
    return {
        "depreciation_czk": money(depreciation),
        "depreciated_building_czk": money(replacement - depreciation),
        "value_czk": money(land + replacement - depreciation),
    }


def residual(obj):
    mapping(obj, "residual")
    value = (
        nonnegative(obj, "gdv_czk")
        - nonnegative(obj, "development_costs_czk")
        - nonnegative(obj, "finance_costs_czk")
        - nonnegative(obj, "developer_profit_czk")
    )
    return {
        "static_residual_czk": money(value),
        "negative_residual": value < 0,
        "interpretation": "Neproveditelné za zadaných předpokladů; nejde o automatickou zápornou tržní cenu pozemku."
        if value < 0
        else "Statické reziduum; neověřuje časování ani proveditelnost projektu.",
    }


METHODS = {"comparative": comparative, "income": income, "dcf": dcf, "cost": cost, "residual": residual}


def calculate(data):
    mapping(data, "input")
    unknown = set(data) - set(METHODS)
    if unknown:
        raise ValueError("Neznámé metody: " + ", ".join(sorted(unknown)))
    if not data:
        raise ValueError("Není zadána žádná metoda")
    return {name: METHODS[name](values) for name, values in data.items()}


BAZE_Z_PRUZKUMU = {"nabidka": "asking", "prodej_dolozeny": "sale"}


def kostra_z_pruzkumu(pruzkum):
    """Připraví vstup srovnávací metody ze zařazených prodejů v pruzkum-trhu.json.

    Každé srovnání dostane jedinou výchozí korekci: rozdíl plochy proti subjektu
    oceněný vlastní sazbou Kč/m² srovnání. Je označená jako odhad a má se nahradit
    nebo doplnit korekcemi podloženými místními důkazy.
    """
    mapping(pruzkum, "pruzkum")
    subjekt = mapping(pruzkum.get("subjekt"), "subjekt")
    plocha = subjekt.get("plocha_m2")
    typ = subjekt.get("typ_plochy")
    duplicity = {inz.get("duplicita_s") and inz.get("id") for inz in pruzkum.get("inzeraty", [])}
    zaznamy = []
    for inz in array(pruzkum.get("inzeraty"), "inzeraty"):
        if not inz.get("zarazeno") or inz.get("druh") != "prodej" or inz.get("id") in duplicity:
            continue
        if inz.get("typ_plochy") != typ or not inz.get("cena_kc") or not inz.get("plocha_m2"):
            continue
        cena, plocha_srovnani = D(str(inz["cena_kc"])), D(str(inz["plocha_m2"]))
        korekce = []
        if plocha is not None and D(str(plocha)) != plocha_srovnani:
            rozdil = D(str(plocha)) - plocha_srovnani
            korekce.append(
                {
                    "label": "rozdíl plochy",
                    "amount_czk": money(rozdil * cena / plocha_srovnani),
                    "reason": f"subjekt {plocha} m², srovnání {inz['plocha_m2']} m² ({typ})",
                    "evidence": "odhad: výchozí přepočet sazbou srovnání, ověřit místními důkazy",
                }
            )
        zaznamy.append(
            {
                "id": str(inz["id"]),
                "price_basis": BAZE_Z_PRUZKUMU[inz["cenova_baze"]],
                "price_czk": money(cena),
                "source": inz.get("url") or inz.get("doklad") or "pruzkum-trhu.json",
                "weight": 1,
                "adjustments": korekce,
            }
        )
    if not zaznamy:
        raise ValueError("pruzkum-trhu.json nemá žádné zařazené prodeje se stejným typem plochy jako subjekt")
    return {"comparative": zaznamy}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="JSON file; omit to read stdin")
    parser.add_argument("--output", help="Write computed JSON to this path")
    parser.add_argument("--kostra", metavar="PRUZKUM", help="z pruzkum-trhu.json vypsat kostru srovnávací metody")
    args = parser.parse_args()
    if args.kostra:
        try:
            pruzkum = json.loads(Path(args.kostra).read_text(encoding="utf-8"))
            text = json.dumps(kostra_z_pruzkumu(pruzkum), ensure_ascii=False, indent=2) + "\n"
            if args.output:
                Path(args.output).write_text(text, encoding="utf-8")
            else:
                sys.stdout.write(text)
            return 0
        except (ValueError, KeyError, TypeError, OSError) as error:
            print(f"Chyba vstupu: {error}", file=sys.stderr)
            return 2
    try:
        raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
        data = json.loads(raw, parse_float=D, parse_int=D)
        result = calculate(data)
        output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            Path(args.output).write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
        return 0
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError) as error:
        print(f"Chyba vstupu/výpočtu: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for proud in (sys.stdout, sys.stderr):  # konzole Windows nemusí umět UTF-8
        if hasattr(proud, "reconfigure"):
            proud.reconfigure(encoding="utf-8")
    sys.exit(main())
