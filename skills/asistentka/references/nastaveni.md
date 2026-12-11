# Úvodní nastavení asistentky

Jednou, asi 5 minut. Ptej se **po jedné otázce**, vykej, nabízej výchozí volbu, kterou stačí
potvrdit. Nic nezapisuj, dokud makléř neschválí shrnutí na konci (krok 9).

Pracovní kořen najdi podle [složky nemovitosti](../../../references/slozka.md#pracovní-kořen-a-rejstřík).
Když už `asistentka.md` existuje, ukaž aktuální nastavení a zeptej se, co změnit; ostatní nech.

## Otázky

1. **Pošta a kalendář.** „Používáte Gmail s Google Kalendářem, nebo Outlook (Microsoft 365)?“
   Ověř, že konektor funguje: vyhledej 1 zprávu z posledních 7 dní a načti události na
   dnešek. Když konektor chybí nebo hlásí přihlášení, řekni: „V aplikaci Claude otevřete
   Nastavení → Konektory a připojte <Gmail a Google Kalendář / Microsoft 365>. Pak napište
   ‚hotovo‘.“ Bez funkční pošty a kalendáře nastavení nedokončuj.
2. **Výchozí místo.** „Odkud vyrážíte na prohlídky? Adresa kanceláře nebo domova.“
   Spusť `python3 <skill>/scripts/dojezdy.py geokoduj "<adresa>"`. Když vrátí chybu
   s `url` (skript nemá síť, např. v cloudovém kontejneru), stáhni tu adresu nástrojem pro web,
   ulož odpověď do `.asistentka/ruian.json` a spusť znovu s `--odpoved` na ten soubor. Když
   vrátí jinou chybu, požádej o přesnější adresu (ulice, číslo, obec). Ukaž makléři `adresa_ruian`
   z výsledku a nech ji potvrdit.
3. **Prohlídky.** Nabídni výchozí a nech upravit: „Prohlídky dělám po–pá 9:00–18:00, trvají
   30 minut, mezi schůzkami chci 15 minut rezervu, jezdím autem. Sedí to?“
4. **Režim kalendáře.** „Mám navržené termíny rovnou předběžně zablokovat v kalendáři
   (doporučuji – nikdo vám je mezitím neobsadí), nebo je jen navrhovat v odpovědi?“
5. **Kolikrát denně.** „Kontrolovat poštu 3× denně v 7:00, 12:00 a 16:00 v pracovní dny,
   nebo jinak (1–3× denně, vlastní časy)?“
6. **Mapy.com (nepovinné).** „Chcete přesnější dojezdy podle skutečné trasy? Stačí
   bezplatný API klíč z developer.mapy.com. Jinak počítám dojezdy odhadem, což na plánování
   dne stačí.“ Klíč nikdy neopakuj v odpovědi.
7. **Počáteční data.** „Jak naplníme přehled zakázek a klientů?
   a) projdu poštu za posledních 90 dní a najdu nemovitosti a klienty sama,
   b) nahrajete export z dosavadního CRM nebo Excel,
   c) začneme prázdný a doplňuje se průběžně.“
8. **Profil makléře.** Když `makler.md` chybí, zeptej se na jméno, firmu, telefon a podpis
   (ostatní pole podle [zacit](../../zacit/SKILL.md#3-profil-makléře-jednou)).

## 9. Shrnutí a souhlas

Ukaž shrnutí všech voleb a jednu větu o datech:
„Údaje o klientech (jména, kontakty, shrnutí komunikace) budou v přehledu na claude.ai
ve vašem účtu (cloud Anthropic) a dokumenty ve složce Nemovitosti na tomto počítači.
Do přehledu neukládám celé e-maily, jen krátké shrnutí a odkaz. Odkaz na přehled nesdílejte
s nikým, kdo nemá vidět údaje klientů – kdo ho dostane, uvidí je.“
Teprve po „ano“ pokračuj.

## 10. Co se vytvoří

1. **CRM artefakt.** Před prvním publikováním zavolej `guide` (téma `pages`) serveru artefaktů.
   Šablonu nejdřív zkopíruj do `<kořen>/.asistentka/crm.html` a publikuj tu kopii:
   `publish_files` s `{"as": "index.html", "path": "<kořen>/.asistentka/crm.html"}`,
   titul „Asistentka – <jméno makléře>“, ikona `table`. Když klient soubor odmítne, přečti
   ho a publikuj přes `publish_version` s `content`. Pak `read_declaration` a
   `declare_capabilities` s `{"db": {}, "user": {}}`. Zapiš `stav/beh`
   `{"posledni_beh": <teď − 1 den>, "posledni_uplny": null}`.
2. **`Nemovitosti/asistentka.md`** (přesně tento formát; skripty a postupy z něj čtou):

```markdown
# Asistentka – nastavení

- Pošta a kalendář: gmail
- Výchozí místo: Vinohradská 12, Praha 2 | 50.07859, 14.43450
- Prohlídky: po 09:00–18:00; ut 09:00–18:00; st 09:00–18:00; ct 09:00–18:00; pa 09:00–18:00
- Délka prohlídky: 30
- Rezerva: 15
- Doprava: auto
- Režim kalendáře: predbezne
- Kontroly pošty: 07:00, 12:00, 16:00 | po–pá
- Mapy.com API klíč:
- Limity: makler_neodpovedel_pd=2; klient_neodpovedel_dni=5; zakazka_bez_aktivity_dni=14; zpetna_vazba_dni=1; shrnuti_vlastnik_dni=7
- Platnost předběžné rezervace: 48
- CRM artefakt: <url> | <slug>
- Naplánovaná úloha: <taskId>
- Nastaveno: 2026-12-10
```

   Hodnoty: pošta `gmail` / `outlook`; doprava `auto` / `mhd`; režim `predbezne` / `navrhovat`;
   dny prohlídek klíči `po ut st ct pa so ne`; minuty jako celá čísla.
3. **Naplánovaná úloha** (`create_scheduled_task`), jedna pro všechny časy:
   - `taskId`: `asistentka-posta`
   - `title`: „Asistentka – kontrola pošty“
   - `cronExpression`: minuty a hodiny z voleb, např. `0 7,12,16 * * 1-5`
     (různé minuty → jedna úloha na každý čas: `asistentka-posta-0730` …)
   - `prompt`:
     ```
     Spusť skill „asistentka“ z pluginu Airealitniakademie Makléř v režimu „plánovaný běh“.
     Pracovní kořen: <absolutní cesta ke složce Nemovitosti>.
     Nastavení je v <kořen>/asistentka.md, CRM artefakt má slug <slug>.
     Nic neodesílej, nepodepisuj ani nezveřejňuj: výstupem jsou koncepty v poště,
     předběžné rezervace v kalendáři, zápisy do CRM artefaktu a soubory ve složce.
     ```
   Řekni makléři: „Kontrola běží, jen když je aplikace Claude zapnutá. Když bude vypnutá,
   proběhne hned po spuštění a zpracuje vše od minule.“
4. **Počáteční data** podle volby v kroku 7:
   - a) **Import z pošty**: projdi příchozí i odeslanou poštu za 90 dní po dávkách po 50
     zprávách (nejnovější první). Použij třídění z [běhu](beh.md#2-zařazení), ale **nepiš
     koncepty, nerezervuj a nevytvářej úkoly** pro staré věci. Sestav návrh: tabulka
     nemovitostí (adresa, druh, fáze odhadem, počet poptávek) a klientů (jméno, e-mail, role,
     nemovitosti). Ukaž ji, nech opravit, po schválení zapiš (`zdroj: "import"`), zakládej
     složky přes `python3 <skill>/../zacit/scripts/nemovitosti.py --koren "<kořen>" zalozit …` a geokóduj adresy. Zapiš běh typu `import`.
   - b) **Export z CRM / Excel**: přečti soubor (skill `xlsx` pro .xlsx/.csv), namapuj
     sloupce na pole z [crm.md](crm.md), ukaž prvních 10 řádků po namapování a počet
     ostatních, po schválení zapiš (`zdroj: "import"`).
   - c) nic.
   Ve všech případech projdi také existující složky (`python3 <skill>/../zacit/scripts/nemovitosti.py --koren "<kořen>" seznam --json`) a
   nabídni jejich založení v CRM.
5. **Profil** `makler.md`, pokud ho vytváříš.

## 11. Konec

Pošli odkaz na CRM artefakt, řekni, kdy proběhne první kontrola, a nabídni „Mám ji spustit
hned teď?“ (ruční běh podle [běhu](beh.md)).

## Změna nastavení později

„Změň čas kontroly“, „přepni na jen navrhování“ apod.: uprav `asistentka.md` a u času
i naplánovanou úlohu (`update_scheduled_task`). Nic dalšího se neptej.
