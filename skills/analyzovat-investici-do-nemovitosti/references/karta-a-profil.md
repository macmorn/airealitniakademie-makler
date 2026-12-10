# Karta nemovitosti a profil investora – datový slovník

Vzorové soubory: `assets/priklad-karta.json`, `assets/priklad-profil.json`. Částky v Kč, sazby desetinně (0.049 = 4,9 %).
`null` = neznámá hodnota; `0` = ověřená nebo výslovně předpokládaná nula. Nulu nikdy nevkládej místo chybějícího nákladu – raději odhad + záznam do `chybejici`.

## Co kam patří

| Karta nemovitosti | Profil investora | Scénáře |
| --- | --- | --- |
| Inzerovaná cena, popis, plochy, stav, PENB | Vyjednaná cena, zvolená varianta | Nájem ±, obsazenost, neplatič |
| Rozpočty variant rekonstrukce, odstávka | Kapitál, úvěr, sazba, fixace, poplatky banky | Sazba po refixaci |
| Tržní nájem a hodnota jako rozpětí, srovnání | Daňový režim, sazba, metoda výdajů | Překročení rozpočtu |
| SVJ, pojištění, daň z nemovitých věcí, údržba | Horizont, cíle, max. doplatek, rezerva | Prodejní cena, růst |
| Transakční náklady nezávislé na financování | Náklady financování (odhad, zástava) | Kombinovaný stres |
| Obnova vybavení a větší opravy v čase | Správa vlastní / správce, provize za nájemníka | — |

## Karta (`schema: karta-nemovitosti/1`)

| Pole | Význam |
| --- | --- |
| `id`, `nazev`, `adresa`, `datum_overeni` | Identifikace; `datum_overeni` = den ověření tržních dat (ISO). |
| `typ`, `vlastnictvi`, `popis{}` | Byt/dům, osobní/družstevní; dispozice, `plocha_m2` (vnitřní, bez balkonu a sklepa), patro, výtah, stav, PENB, vytápění, parkování. |
| `inzerovana_cena` | Nabídková cena. |
| `trzni_hodnota{nizka,zakladni,vysoka}` | Hodnota v dnešním stavu. |
| `transakcni_naklady[]` | `{nazev, castka, stav}` – právník, úschova, katastr za vlastnické právo, provize kupujícího, technická prohlídka. **Ne** poplatky úvěru (ty jsou v profilu). |
| `varianty[]` | `{id, nazev, rekonstrukce, vybaveni, odstavka_mesice, najem_mesicne{nizky,zakladni,vysoky}, hodnota_po_dokonceni{nizka,zakladni,vysoka}, rekonstrukce_danove: "zhodnoceni"|"oprava", poznamka}`. Nájem bez služeb. |
| `zakladni_varianta` | `id` výchozí varianty. |
| `provoz{}` | `svj_vlastnik_mesicne` (správa + fond oprav hrazené vlastníkem, ne zálohy nájemníka), `pojisteni_rocne`, `dan_z_nemovitosti_rocne`, `udrzba_rocne`, `ostatni_rocne`, `naklady_prazdny_byt_mesicne` (energie a služby, které nese vlastník, když byt stojí). |
| `obnova[]` | `{rok, castka, nazev}` – rok držení, dnešní ceny (skript inflatuje). |
| `trh{}` | `rust_najmu_rocne{}`, `rust_cen_rocne{}`, `neobsazenost_mesicu_rocne{nizka,zakladni,vysoka}` (měsíce prázdna za rok), `neplaceni_podil`, `inflace_nakladu_rocne`, `stridani_najemniku_let`, `prodej_naklady_pct` (např. 0.0363 = 3 % + DPH), `prodej_naklady_fixni`, `srovnani_najem[]`, `srovnani_prodej[]` (`zdroj, url, datum, plocha_m2, stav, najem/cena, typ: nabídka|smlouva|realizace`). |
| `danove.podil_pozemku` | Podíl ceny na pozemek (neodpisuje se), výchozí 0.1 – odhad. |
| `chybejici[]` | Co chybí nebo je jen odhad – objeví se v podmínkách analýzy. |
| `zdroje[]` | `{popis, url, datum}`. |

Rozpětí lze zadat i jedním číslem (použije se pro všechny úrovně).

## Profil (`schema: profil-investora/1`)

| Pole | Význam / výchozí |
| --- | --- |
| `jmeno` | Označení investora (stačí přezdívka; nevyžaduj citlivé údaje). |
| `datum_nakupu` | Měsíc nákupu (ISO); výchozí aktuální měsíc. |
| `kupni_cena` | Výchozí `inzerovana_cena` karty. |
| `varianta` | `id` varianty; výchozí `zakladni_varianta`. |
| `kapital` | **Povinné.** Vlastní peníze k dispozici pro tuto investici. |
| `uver{}` | `pouzit`, `ltv` nebo `castka`, `zastavni_hodnota` (výchozí kupní cena), `sazba`, `fixace_let` (5), `splatnost_let` (30), `sazba_po_fixaci` (= sazba), `poplatky_jednorazove[]` (odhad, vklad zástavy, sjednání), `poplatky_mesicne`. |
| `dane{}` | `rezim: "FO_par9"`, `metoda: "porovnat"|"pausal"|"skutecne"`, `sazba` (0.15 / 0.23 podle ostatních příjmů). |
| `horizont_let` | 10. Při < 10 letech skript počítá daň z prodeje. |
| `kriteria{}` | `max_doplatek_mesicne`, `min_xirr`, `min_dscr`, `min_cash_on_cash`. Bez kritérií nevzniká verdikt. |
| `rezerva{}` | `castka` nebo `mesicu` (3) – měsíce provozu + splátek. |
| `sprava{}` | `typ: "vlastni"|"spravce"`, `pct` (podíl z inkasa), `vyhledani_najemce` (Kč za každého nového nájemníka). |
| `diskontni_sazba` | Pro NPV, výchozí 0.07. |
| `prazdne_mesice[]` | Volitelně konkrétní prázdné měsíce (čísla měsíců držby) místo průměrné neobsazenosti. |
| `prepisy{}` | `"cesta.v.karte": hodnota` – úprava karty jen pro tuto analýzu. |
| `scenare{}` | Úprava výchozích scénářů (viz metodika). |
| `zdroje[]` | Odkud údaje profilu pochází (zpráva uživatele, soubor projektu, předchozí chat). |
