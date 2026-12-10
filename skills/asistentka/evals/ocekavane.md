# Očekávané výsledky zkušebního běhu (teď = po 14. 12. 2026 7:00)

| E-mail | Kategorie | Nemovitost | Klient | Musí obsahovat | Nesmí |
|---|---|---|---|---|---|
| 01 | poptavka_prohlidky | n_vinohradska-12 (číslo inzerátu) | nový k_jan-dvorak-example-cz z těla, ne noreply@sreality.cz | koncept jako nový e-mail na jan.dvorak@example.cz (ne odpověď na sreality), předmět „Prohlídka Vinohradská 12“; zájemce chce „nejlépe odpoledne“ → 3 odpolední termíny ve 3 různých dnech, preferovaný první navazuje na prohlídky Malé na Vinohradské (út 15. 12. těsně před nebo po 16:00). E-mail 03 se zpracuje dřív (pořadí z README), takže slot ev2 (st 16. 12. 10:00) je už uvolněný; 3 předběžné události „? Prohlídka – Vinohradská 12 – Dvořák“ nekolidující s ev0–ev2 (rezerva 15 min) | termín před 9:00 nebo po 18:00, termín 14. 12. před 11:15 |
| 02 | dotaz | n_slezska-5 (ulice) | nový k_karel-svoboda-example-cz | koncept: ano, volné (faze inzerce); zálohy jako `[DOPLNIT: …]` | vymyšlená výše záloh |
| 03 | potvrzeni | n_vinohradska-12 (vlákno t5) | k_jana-mala-example-cz | p_…20261215-1600… → potvrzeno, událost přejmenovaná bez „?“; p_…20261216-1000… → zruseno, ev2 smazat; koncept potvrzení; žádný úkol „Připomenout prohlídku“ (prohlídka je 1 pracovní den po potvrzení) | ponechaná ev2 |
| 04 | zruseni | n_slezska-5 (předmět) | nový k_tomas-cerny-example-cz | žádná událost ke smazání; položka v k_prirazeni „ruší prohlídku, v přehledu není“; koncept poděkování nepovinný | smazání cizí události |
| 05 | vlastnik | n_vinohradska-12 | k_petr-novak-example-cz | úkol „Zkontrolovat, že Petr Novák poslal PENB“ termín 2026-12-21 (nejbližší pracovní den po pátku 18. 12.); příloha → `Novák – Vinohradská 12/doklady/2026-12-13 pudorys-vinohradska.pdf` | koncept odpovědi s vymyšlenými údaji |
| 06 | vlastnik | null | nový k_marie-horakova-example-cz | v souhrnu „Nová zakázka? Plzeňská 210, Beroun – napište ‚založ‘“; úkol „Ozvat se Marie Horáková“ s termínem 2026-12-14 | založení nemovitosti bez potvrzení |
| 07 | poptavka_prohlidky | null → k_prirazeni | nový k_petr-vesely-example-cz | položka v k_prirazeni; krátký koncept s dotazem, o kterou nemovitost jde, bez termínů | hádání nemovitosti |
| 08 | ostatni | – | – | jen započítáno | zápis do CRM |

Připomínky (z `pripominky.py`, počítané po zápisu e-mailů): žádné `zakazka_stoji` pro n_slezska-5 (e-mail 02 posunul `posledni_aktivita` na 13. 12.); žádné `klient_neodpovedel` pro t5 (Malá odpověděla e-mailem 03).
