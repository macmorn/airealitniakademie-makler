# Zkušební běh

Ověří třídění, párování, koncepty, úkoly a prohlídky **bez pošty, kalendáře a artefaktu**.

1. Vstupy: `asistentka.md` a `makler.md` (nastavení a profil makléře „Jana Příkladová“,
   CRM slug `test`; stejný formát jako ostrá nastavení), `crm.json` (stav CRM jako by vrátil `db_list`), `emaily/*.md` (hlavička + tělo),
   kalendář = `crm.json → kalendar`, „teď“ = `crm.json → nyni`.
   `stav/beh` se v testu ignoruje: všechny e-maily jsou nové a zpracují se bez ohledu
   na čas. Platí pořadí z [běhu](../references/beh.md#2-zařazení): nejdřív `potvrzeni`,
   `zruseni`, `presun`, pak dávka `poptavka_prohlidky`, pak zbytek.
2. Postupuj podle [běhu](../references/beh.md) a [prohlídek](../references/prohlidky.md)
   se změnami: zprávy čti ze souborů; místo konceptů, událostí a zápisů do databáze piš
   vše do `evals/vysledek.md` (jen při vývoji v repozitáři; v nainstalovaném pluginu do
   `<kořen>/.asistentka/evals/`) (oddíl na každý e-mail: kategorie, nemovitost, klient,
   zápisy do CRM, koncept celým textem, události, úkoly); skripty spouštěj normálně
   (vstupy do `evals/.prac/`).
3. Porovnej `vysledek.md` s `ocekavane.md` a vypiš tabulku: e-mail | očekávané | skutečné | OK.
4. `vysledek.md` a `.prac/` necommituj.
