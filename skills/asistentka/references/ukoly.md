# Projekty, úkoly a připomínky

## Fáze zakázky

`nabor` → `smlouva` → `priprava` → `inzerce` → `rezervace` → `prevod` → `uzavreno`.
Asistentka zapisuje jen `navrh_faze`, a jen když v poště vidí jasný signál:

| Signál v poště | Návrh |
|---|---|
| podepsaná zprostředkovatelská / rezervační smlouva s RK od vlastníka | `priprava` |
| makléř posílá odkaz na zveřejněný inzerát / portál potvrzuje zveřejnění | `inzerce` |
| rezervační smlouva se zájemcem, rezervační poplatek | `rezervace` |
| kupní / nájemní smlouva, návrh na vklad, úschova | `prevod` |
| vklad do KN proveden, předávací protokol, nájemní smlouva podepsaná | `uzavreno` |

V souhrnu: „Navrhuji posunout Vinohradská 12 do fáze Rezervace (rezervační smlouva
od p. Dvořáka). Potvrďte v přehledu.“

## Úkoly z pošty

Vytvoř úkol (`ukoly/u_…`, `zdroj: "email:<id>"`), když zpráva obsahuje:
- **slib makléře** v odeslané poště: „pošlu do pátku“, „ozvu se po víkendu“ → úkol pro
  makléře s termínem,
- **požadavek na makléře**: „pošlete prosím PENB“, „potřebujeme výpis z katastru“,
- **slib druhé strany**: „podklady pošlu ve středu“ → úkol „Zkontrolovat, že <kdo> poslal
  <co>“ s termínem nejbližší pracovní den po slíbeném dni,
- **prosba o kontakt** od vlastníka nebo nového klienta („ozvěte se“, „mohl byste se
  ozvat“) → úkol „Ozvat se <jméno>“ s termínem nejbližší pracovní den po zprávě,
- **termín**: podpis, předání, odhad banky (navíc nabídni zápis do kalendáře v souhrnu).

Relativní termíny převeď na datum od data zprávy: „do pátku“ je nejbližší budoucí pátek. Bez termínu `termin: null`.
Duplicitu (stejná zakázka, podobný název, otevřený) nezakládej.
Úkol uzavři (`stav: "hotovo"`), když v poště vidíš splnění (příloha dorazila, odpověď
odešla). Pole `stav` neměň, pokud je v `upraveno_maklerem`.

Makléř může v konverzaci napsat „přidej úkol …“ – založ ho se `zdroj: "makler"` a
`upraveno_maklerem: ["nazev", "termin", "stav"]`.

## Připomínky

Lhůty počítá skript. Sestav `<kořen>/.asistentka/pripominky.json` a spusť
`python3 <skill>/scripts/pripominky.py --vstup …`:

- `nyni`, `limity` z `asistentka.md`,
- `vlakna`: zprávy z `komunikace` posledních 30 dní **seskupené podle `vlakno_id`**; pro každé
  vlákno `id` (= `vlakno_id`), `klient_id`, `nemovitost_id`, `posledni_prichozi`,
  `posledni_odchozi`, `ceka_na_klienta` (z poslední odchozí),
- `ukoly`, `nemovitosti`, `prohlidky` z CRM.

Každý objekt v `ukoly`, `nemovitosti`, `prohlidky` a `vlakna` musí mít `id` (u dokumentů
z CRM je to id dokumentu) a pole na první úrovni (zploštělá, bez vnořených objektů):

```json
{"nyni": "2026-12-14T07:00:00+01:00", "limity": {"makler_neodpovedel_pd": 2},
 "vlakna": [{"id": "t1", "klient_id": "k_…", "nemovitost_id": "n_…", "posledni_prichozi": "<ISO>", "posledni_odchozi": null, "ceka_na_klienta": false}],
 "ukoly": [{"id": "u_…", "nemovitost_id": "n_…", "termin": "2026-12-15", "stav": "otevreny"}],
 "nemovitosti": [{"id": "n_…", "faze": "inzerce", "posledni_aktivita": "<ISO>"}],
 "prohlidky": [{"id": "p_…", "nemovitost_id": "n_…", "klient_id": "k_…", "stav": "potvrzeno", "konec": "<ISO>", "platnost_do": null, "zpetna_vazba": ""}]}
```

Výsledky → `souhrn.pripominky` (lidský text) a akce:

| `navrh` | Akce |
|---|---|
| `odpovedet` | když ještě není koncept, připrav ho (běh, krok 3) |
| `koncept_pripominky` | koncept zdvořilé připomínky klientovi do vlákna |
| `vyridit` / `pripravit` | jen připomínka; když jde úkol připravit (níže), připrav |
| `uvolnit` | [prohlídky](prohlidky.md#vypršelé-předběžné-rezervace) |
| `dotaz_zajemci` | koncept dotazu na dojem z prohlídky |
| `shrnuti_vlastnikovi` | koncept shrnutí prohlídek pro vlastníka (počet, dojmy, doporučení) |
| `podklad_cena` | spusť skill `ocenit-nemovitost` pro aktualizaci a připrav podklad ke schůzce o ceně |
| `zkontrolovat` | jen připomínka |

Stejnou připomínku na stejný objekt dávej do souhrnu jen jednou denně (úplný běh);
koncepty k ní jen jednou (zkontroluj `komunikace.koncept`).
Úkol s termínem dnes, který vznikl v tomto běhu, nedávej do souhrnu podruhé jako připomínku
(makléř ho vidí jako nový úkol).

## Co připravíš sama

Úkol pak dostane `stav: "pripraveno"` a `pripraveno: "<co a kde>"`.

- **Přílohy z pošty:** dokumenty (smlouvy, PENB, půdorysy, LV) ulož do
  `<kořen>/<slozka>/doklady/`, fotky do `<kořen>/<slozka>/fotky/` (viz
  [složka nemovitosti](../../../references/slozka.md#uspořádání)). Název je
  `RRRR-MM-DD <původní název souboru>`, datum je datum zprávy. Na Google Disku přílohu otevři
  v prostředí pro kód, ulož ji do pracovní kopie a na Disk ji dostane [Uložení](../../../references/slozka.md#uložení)
  jako nový soubor; přílohu nikdy nepřesouvej odjinud z Disku.
- **Veřejné údaje** při založení zakázky nebo na požádání: informativní údaje z Nahlížení
  do katastru (parcela, LV, vlastníci jen jménem a podílem – bez data narození a adresy,
  plomby, zástavy, věcná břemena) do `katastr.md`; odkaz na územní
  plán obce a mapu okolí do `okoli.md`. Když web chce CAPTCHA, přihlášení nebo platbu,
  nepokračuj a vytvoř úkol pro makléře s odkazem.
- **Jiné skilly pluginu:** fáze `priprava` potvrzena → `pruzkum-trhu`, pak koncept
  inzerátu (`napsat-inzerat`) jako soubor, nezveřejnit; připomínka `podklad_cena` →
  `ocenit-nemovitost`. Spouštěj je jen při ručním nebo úplném běhu a jen jednou na zakázku
  a fázi.
- **Koncepty e-mailů** z tabulky výše.
- **Kalendář:** předběžné rezervace, termíny z úkolů jako připomínky (jen se svolením
  v `souhrn.k_rozhodnuti`: „Mám zapsat podpis smlouvy 18. 12. do kalendáře?“ – při ručním běhu se zeptej).

## Co nikdy

Odeslat, podepsat, zveřejnit; nic placeného (oficiální výpis z KN, objednávka PENB,
fotografa) – připrav objednávku nebo postup a úkol; přihlašovat se za makléře do cizích
systémů; psát vlastní smluvní text – smlouvy jen předvyplň ze šablony makléře ve složce,
pokud existuje.
