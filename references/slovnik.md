# Slovník: společné pojmy a číselníky

Jeden slovník pro všechny dovednosti, aby stejná věc měla všude stejné jméno.
Hodnoty číselníků přebíráme z importní specifikace Sreality v3.0.0 (říjen 2024),
protože je to nejúplnější veřejný popis polí českého inzerátu. Odkazy na zdroje
jsou na konci; text zdrojů nepřebíráme, jen hodnoty polí.

Hodnota v JSON je vždy malými písmeny bez diakritiky (sloupec „klíč“), v textu pro
lidi píšeme český název.

## Druh nabídky

| Klíč | Název | Poznámka |
|---|---|---|
| `prodej` | Prodej | |
| `pronajem` | Pronájem | portál chce datum nastěhování |
| `drazba` | Dražba | |
| `podil` | Podíl | spoluvlastnický podíl je samostatný druh nabídky se zlomkem (např. 1/2), ne druh vlastnictví |

## Typ nemovitosti a podtyp

**Byty (dispozice):** `1+kk`, `1+1`, `2+kk`, `2+1`, `3+kk`, `3+1`, `4+kk`, `4+1`,
`5+kk`, `5+1`, `6 a více`, `atypicky` (Atypický), `pokoj` (Pokoj).

**Domy:** rodinný, vila, na klíč, chata, chalupa, zemědělská usedlost,
památka/jiné, vícegenerační dům. U domu se uvádí počet pokojů (1–4, 5 a více, atypický)
a zda je přízemní, nebo patrový.

**Pozemky:** bydlení, komerční, pole, lesy, louky, zahrady, rybníky, sady/vinice, ostatní.

**Ostatní:** garáž, garážové stání, vinný sklep, půdní prostor, mobilheim, ostatní.

Komerční nemovitosti zatím neřešíme (mimo rozsah).

**Typ určuje kolaudace nebo způsob využití v katastru, ne dojem z fotek.**
Rekreační objekt není rodinný dům a nebytový prostor není byt; záměna je klamavá
reklama, za kterou ČOI ukládá pokuty.

## Vlastnictví

| Klíč | Název | Poznámka |
|---|---|---|
| `osobni` | osobní (OV) | |
| `druzstevni` | družstevní (DV) | převádí se členský podíl v družstvu, ne zápis v katastru. Cena = součet všech plateb kupujícího. Uvádí se, zda je možný převod do OV |
| `statni_obecni` | státní/obecní | |

DV a OV se nesrovnávají jako rovnocenné bez doložené tržní korekce.

## Stav objektu

`velmi_dobry` (Velmi dobrý), `dobry` (Dobrý), `spatny` (Špatný), `ve_vystavbe`
(Ve výstavbě), `projekt` (Projekt), `novostavba` (Novostavba), `k_demolici`
(K demolici), `pred_rekonstrukci` (Před rekonstrukcí), `po_rekonstrukci`
(Po rekonstrukci), `v_rekonstrukci` (V rekonstrukci).

Portálový stav říká, co tvrdí inzerát. Náš vlastní posudek stavu z fotek se zapisuje
zvlášť slovními třídami: k zásadní rekonstrukci / částečně rekonstruovaný /
udržovaný / nově rekonstruovaný / nadstandard.

## Konstrukce (stavba)

`drevostavba`, `cihlova`, `kamenna`, `montovana`, `panelova`, `skeletova`,
`smisena`, `modularni`.

## Plochy

**Typy ploch se nikdy nesčítají a nesrovnávají mezi sebou.** Každá plocha v JSON
má u sebe typ.

| Klíč | Název | Co obsahuje |
|---|---|---|
| `uzitna` | užitná plocha | místnosti uvnitř obvodových zdí; bez balkonu, lodžie, terasy a sklepa |
| `celkova` | celková plocha | podle portálu včetně balkonu, terasy, garáže a sklepů |
| `podlahova` | podlahová plocha bytu (NV 366/2013) | měří se k vnitřnímu líci zdí včetně příček; bez balkonů, lodžií, teras a sklepních kójí. Developeři proto někdy uvádějí dvě čísla |
| `zastavena` | zastavěná plocha | u domů; nesrovnává se s užitnou |
| `pozemek` | plocha pozemku | u domů zvlášť od užitné |

Dílčí plochy (balkon, lodžie, terasa, sklep, zahrada, garáž) uvádíme samostatně
a neoceňujeme je stejnou sazbou za m² jako vnitřek bytu.

Plochu nedovozujeme z půdorysu bez měřítka.

## Energetická náročnost (PENB)

V inzerci se uvádí **jen třída neobnovitelné primární energie** a v reklamě
**stejně velkým písmem jako cena**.

| Třída | Název |
|---|---|
| A | Mimořádně úsporná |
| B | Velmi úsporná |
| C | Úsporná |
| D | Méně úsporná |
| E | Nehospodárná |
| F | Velmi nehospodárná |
| G | Mimořádně nehospodárná |

Když makléř grafickou část průkazu nedostal, uvádí se nejhorší třída, tedy **G**
(§ 7a zákona 406/2000 Sb.). U průkazu zapisujeme i vyhlášku (148/2007, 78/2013,
264/2020) a měrnou spotřebu v kWh/m² za rok, pokud je známa. Průkaz platí 10 let.

## Podlaží

V textu píšeme `N. patro (N+1. NP)`, například `3. patro (4. NP)`.
Přízemí píšeme `přízemí (1. NP)`. Jak počítá podlaží importní pole portálu
(přízemí jako 0, nebo 1), není ověřeno; v JSON proto ukládáme **nadzemní podlaží (NP)**.

## Cena

| Klíč | Význam |
|---|---|
| `nabidka` | nabídková (inzerovaná) cena |
| `prodej_dolozeny` | realizovaná cena doložená dokladem s částkou a datem (kupní smlouva, výpis) |

Cena v inzerátu má být **konečná**: v korunách, včetně provize a DPH.
„Info v RK“, „cena na vyžádání“ nebo „+ provize“ portály nepřipouštějí.
U nájmu se nájemné, služby, energie a parkování zapisují zvlášť.

## Stav inzerátu

`aktivni`, `rezervovano`, `stazeno`, `prodano_uvedeno` (inzerát tvrdí prodej,
bez doložené částky), `prodej_overen` (máme doklad), `nezjisteno`.

## Zdroje

- Sreality, importní specifikace v3.0.0: <https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf>
- Sreality, Pravidla inzerce: <https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/>
- Zákon 406/2000 Sb., § 7a: <https://www.zakonyprolidi.cz/cs/2000-406>
- Vyhláška 264/2020 Sb.: <https://www.zakonyprolidi.cz/cs/2020-264>
- MMR, výpočet podlahové plochy podle NV 366/2013 (dopis z 9. 12. 2025): <https://mmr.gov.cz/getmedia/0f223fee-dc3c-4b93-a246-95ec2fdf6e00/MMR-79198-2025-31-ze-dne-9-12-2025-%28Vypocet-podlahove-plochy%29_1.pdf.aspx?ext=.pdf>
- ČOI, pokuta za záměnu typu stavby: <https://coi.gov.cz/wp-content/uploads/2026/07/26-07-17-ri-brno-z-106.pdf>

Ověřeno k 10. 12. 2026.
