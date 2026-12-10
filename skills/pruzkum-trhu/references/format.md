# Formát souboru pruzkum-trhu.json

Jeden soubor na nemovitost, uložený ve [složce nemovitosti](../../../references/slozka.md).
Čtou ho `souhrn.py` a další dovednosti (ocenění, nábor, investice). Hodnoty číselníků
jsou klíče ze [slovníku](../../../references/slovnik.md). Vzor: [priklad.json](../assets/priklad.json).

## Hlavička

| Pole | Povinné | Obsah |
|---|---|---|
| `verze` | ano | `1` |
| `datum` | ano | datum, ke kterému průzkum platí, `RRRR-MM-DD` |
| `druh_pruzkumu` | ne | `["prodej"]`, `["pronajem"]` nebo obojí |
| `subjekt` | ano | profil posuzované nemovitosti, viz níže |
| `kriteria` | ne | seznam rozšíření hledání: `{"zmena": "…", "duvod": "…"}` |
| `inzeraty` | ano | všichni prověření kandidáti, i vyřazení |
| `regionalni_kontext` | ne | statistiky ČÚZK / ČSÚ, viz níže |
| `neovereno` | ne | volné věty o tom, co nešlo ověřit |

## subjekt

| Pole | Povinné | Obsah |
|---|---|---|
| `typ` | ano | byt, rodinný dům, pozemek … |
| `typ_plochy` | ano | `uzitna`, `celkova`, `podlahova`, `zastavena`, `pozemek` |
| `plocha_m2` | doporučené | bez něj skript nespočítá hodnotu pro subjekt |
| `dispozice` | ne | `2+kk` … |
| `vlastnictvi` | ne | `osobni`, `druzstevni`, `statni_obecni` |
| `podlazi_np` | ne | nadzemní podlaží, číslo |
| `stav` | ne | slovní třída ze slovníku |
| `lokalita` | ne | obec a část, případně ulice |
| `presnost_lokality` | ne | `presna`, `ulice`, `cast_obce` |
| `zdroj` | ne | odkud profil pochází (`nemovitost.md`, zpráva makléře …) |

## inzeraty[]

| Pole | Povinné | Obsah |
|---|---|---|
| `id` | ano | ID inzerátu na portálu, nebo vlastní označení |
| `druh` | ano | `prodej`, `pronajem` |
| `cenova_baze` | ano | `nabidka`, `prodej_dolozeny` |
| `zarazeno` | ano | `true` = počítá se, `false` = vyřazeno |
| `duvod` | doporučené | proč zařazeno či vyřazeno |
| `url`, `portal`, `datum_pristupu` | doporučené | odkud a kdy |
| `stav_inzeratu` | ne | `aktivni`, `rezervovano`, `stazeno`, `prodano_uvedeno`, `prodej_overen`, `nezjisteno` |
| `cena_kc` | pro výpočet | prodej: celková cena; pronájem: měsíční nájemné bez služeb |
| `cena_konecna` | doporučené | `true`, když je ověřeno, že cena zahrnuje provizi a DPH |
| `sluzby_kc` | ne | u pronájmu zálohy na služby a energie měsíčně |
| `plocha_m2`, `typ_plochy` | pro výpočet | typ musí odpovídat subjektu |
| `dilci_plochy` | ne | např. `{"balkon": 4.1, "sklep": 3}` |
| `dispozice`, `vlastnictvi`, `podlazi_np`, `stav_objektu`, `konstrukce` | ne | klíče ze slovníku |
| `lokalita` | ne | obec, část, ulice; slouží i k hledání duplicit |
| `projekt` | ne | název developerského projektu |
| `fotky_prohlednute` | doporučené | seznam skutečně prohlédnutých fotek, např. `"3 kuchyň"` |
| `zjisteni` | ne | co bylo na fotkách vidět |
| `duplicita_s` | ne | ID inzerátu, jehož je tento duplicitou |
| `doklad` | u `prodej_dolozeny` | co prodej dokládá (smlouva, výpis) a datum |

Neznámé hodnoty vynech nebo dej `null`. Nikdy je nenahrazuj nulou.

## regionalni_kontext[]

`{"zdroj": "ČÚZK …", "url": "…", "obdobi": "3. čtvrtletí 2026", "ukazatel": "…", "hodnota": "…"}`
