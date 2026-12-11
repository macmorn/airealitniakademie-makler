# Jeden běh kontroly pošty

Spouští ho naplánovaná úloha („plánovaný běh“), makléř („projdi poštu“, „co je nového“)
nebo zkušební sada („zkušební běh“, viz [evals](../evals/README.md)).
Pracovní soubory dávej do `<kořen>/.asistentka/` (skrytá složka, rejstřík ji ignoruje; na Disk
se neukládá).

**Nikdy:** neodesílej e-mail, nepotvrzuj pozvánky jménem makléře, nemaž zprávy, neměň
`faze` ani pole z `upraveno_maklerem`.

## 1. Načti stav

1. Přečti `<kořen>/asistentka.md` a `<kořen>/makler.md`. Chybí-li `asistentka.md`,
   nepokračuj a nabídni [nastavení](nastaveni.md).
2. `db_get` `stav/beh` → `posledni_beh`, `posledni_uplny`. **Úplný běh** je první běh dne
   (`posledni_uplny` ≠ dnešek); ostatní jsou průběžné. Ruční běh je vždy úplný.
3. Načti CRM: `db_list` kolekcí `nemovitosti`, `klienti`, `prohlidky`, `ukoly`
   (všechny stránky přes `nextCursor`) a `db_query` `komunikace` s `datum >= dnes − 30 dní`.
4. Zapamatuj si začátek běhu (`b_YYYYMMDD-HHMM`).

Když konektor pošty nebo kalendáře selže (přihlášení vypršelo, chyba): zapiš do `souhrn/dnes`
(`chyby`) a do `behy` větu „Pošta / kalendář nedostupné: <důvod>. Připojte konektor znovu
v Nastavení → Konektory.“, ulož `stav/beh` beze změny `posledni_beh` a skonči.

## 2. Zařazení

Načti příchozí zprávy od `posledni_beh − 15 min` (Gmail: `after:<epoch>` bez
`in:sent`, Outlook: přijaté od času).

**Pořadí zpracování:** nejdřív všechny `potvrzeni`, `zruseni` a `presun`, pak dávka
`poptavka_prohlidky` (uvolněné termíny se tak mohou nabídnout), nakonec ostatní.
Kategorii proto urči u všech zpráv předem. Pro každou zprávu:

1. **Už zpracovaná?** Existuje `komunikace/m_<id>` → přeskoč.
2. **Kategorie:**

| Kategorie | Poznáš podle |
|---|---|
| `poptavka_prohlidky` | žádost o prohlídku; e-maily z portálů (Sreality, Bezrealitky, iDNES Reality, Reality.cz) s kontaktem zájemce |
| `dotaz` | otázka k nemovitosti (cena, dispozice, stav, „je ještě volné?“, hypotéka) bez žádosti o prohlídku |
| `potvrzeni` | odpověď na nabídnuté termíny s výběrem jednoho |
| `zruseni` / `presun` | zájemce prohlídku ruší nebo chce jiný čas |
| `vlastnik` | vlastník nebo zájemce o prodej / pronájem, podklady k zakázce, smlouvy |
| `ostatni` | newslettery, faktury, notifikace, spam, osobní pošta |

   U `ostatni` nic nezapisuj, jen započítej. Jasná žádost o prohlídku zůstává
   `poptavka_prohlidky`, i když je nemovitost nejistá (viz krok 4). Teprve když si nejsi
   jistá kategorií, zvol `dotaz` a do souhrnu dej „k přiřazení“.
3. **Kontakt zájemce:** u portálových e-mailů jméno, e-mail a telefon z těla zprávy
   (odesílatel je portál!), jinak z hlavičky a podpisu.
4. **Párování s nemovitostí** (v tomto pořadí): číslo inzerátu nebo URL inzerátu v
   `nemovitosti.inzeraty`; adresa nebo ulice v textu; předmět vlákna; dřívější komunikace
   ve stejném vlákně. Jedna jistá shoda → přiřaď. Žádná nebo víc → `nemovitost_id: null`
   a položka do `k_prirazeni`. **Nikdy nehádej.**
5. **Klient:** najdi podle e-mailu, pak telefonu. Nový → `klienti/k_…` (role podle
   kategorie, `zdroj: "email:<id>"`). Stávající → doplň jen prázdná pole a `nemovitosti`.
6. **Komunikace:** `komunikace/m_<id>` s jednovětným `shrnuti`.
7. **Nová nemovitost** (kategorie `vlastnik`, nová adresa): nezakládej sama, dej do `souhrn.k_rozhodnuti`
   „Nová zakázka? <adresa> – napište ‚založ‘“ (ne do `k_prirazeni`, ta je jen pro zprávy
   s nejistou nemovitostí). Při ručním běhu se zeptej rovnou.

## 3. Koncepty odpovědí

Pro `dotaz` a `poptavka_prohlidky` (s jistou nemovitostí) jeden koncept odpovědi **do
stejného vlákna** (Gmail: koncept s `threadId`; Outlook: `outlook_create_reply_draft`).
U portálových e-mailů (odesílatel je portál, např. `noreply@sreality.cz`) odpověď do
vlákna by šla portálu: založ **nový e-mail** na adresu zájemce z těla zprávy, předmět
„Prohlídka <ulice číslo>“, a zapiš `vlakno_id` nově vzniklého vlákna. Stejné `vlakno_id`
přepiš i u příchozí portálové zprávy v `komunikace`: odpověď makléře a další komunikace
pak patří k jednomu vláknu (jinak by `makler_neodpovedel` svítilo 30 dní).

- vykání, krátce, styl podle [stylu](../../../references/styl.md), podpis z `makler.md`,
- fakta jen z CRM a ze složky nemovitosti (`nemovitost.md`, `inzerat.md`); co nevíš,
  napiš jako `[DOPLNIT: …]` – makléř to uvidí před odesláním,
- u poptávek termíny podle [prohlídek](prohlidky.md),
- „je ještě volné?“: odpověz podle fáze v CRM (`faze: inzerce` → „podle aktuální nabídky
  je stále v nabídce“) a vždy přidej `[DOPLNIT: potvrďte, že je stále volné]`,
- žádné sliby slev, právní rady ani informace o jiných zájemcích.

**Žádost o prohlídku bez jisté nemovitosti:** krátký koncept s dotazem, o kterou
nemovitost jde (bez termínů), a položka do `k_prirazeni`.

Po vytvoření nastav `komunikace.koncept: "ceka"` a přidej do `souhrn.koncepty`.
U `potvrzeni`, `zruseni`, `presun` postupuj podle [prohlídek](prohlidky.md).
U `vlastnik` vytvoř úkol podle [úkolů](ukoly.md), koncept jen když se ptá na něco,
co je v CRM.

## 4. Odeslaná pošta

Kvůli připomínkám načti odeslané zprávy od `posledni_beh − 15 min`. U vláken, která jsou
v `komunikace`, zapiš `komunikace/m_<id>` se `smer: "odchozi"`, a pokud makléř v odeslané
zprávě čeká odpověď (nabídl termíny, poslal nabídku, ptá se), `ceka_na_klienta: true`.
Koncept, který makléř odeslal, poznáš podle stejného vlákna: nastav u příchozí zprávy
`koncept: "zadny"`.

## 5. Úkoly, fáze a příprava

Podle [úkolů](ukoly.md): úkoly z pošty, návrhy fází, `pripominky.py`, co připravit sama.

## 6. Zápis a souhrn

1. Zapiš změny do CRM (pravidla v [crm.md](crm.md)); u dotčených nemovitostí
   `posledni_aktivita`.
2. Pro každou dotčenou nemovitost vytvoř `<kořen>/.asistentka/stav-<id>.json` a spusť
   `python3 <skill>/scripts/stav.py --vstup … --vystup "<kořen>/<slozka>/stav.md"`.
   Vstup (`klient` je jméno, ne id):
   ```json
   {"aktualizovano": "<ISO>", "nemovitost": {"adresa": "…", "faze": "inzerce", "navrh_faze": null, "cena": 8490000, "druh": "prodej"},
    "ukoly": [{"nazev": "…", "termin": "2026-12-18", "stav": "otevreny"}],
    "prohlidky": [{"zacatek": "<ISO>", "stav": "potvrzeno", "klient": "Dvořák"}],
    "udalosti": [{"datum": "<ISO>", "text": "…"}]}
   ```
3. `souhrn/dnes` (`set`): při úplném běhu nový; při průběžném vezmi stávající, nahraď
   `pripominky` novým výpočtem, `koncepty` doplň o nové a odstraň ty, které už makléř
   odeslal, `k_prirazeni` a `k_rozhodnuti` doplň.
   Texty připomínek piš lidsky: „Paní Malá čeká 3 pracovní dny na odpověď (Slezská 5).“
4. `behy/b_…` s počty a `zmeny` (krátké věty: „Nový klient Jan Dvořák (Vinohradská 12)“).
5. `stav/beh` → `posledni_beh` = začátek běhu; při úplném běhu `posledni_uplny` = dnešek.
6. **Soubory ulož** podle [Uložení](../../../references/slozka.md#uložení): `stav.md`, přílohy,
   `katastr.md`, `okoli.md`; u dotčených nemovitostí `zaznamenat` bez `--vystup`.

## 7. Co říct

- **Plánovaný běh:** jedna až tři věty (co přišlo, kolik konceptů, co je naléhavé) a odkaz
  na CRM. Aplikace ji ukáže jako výsledek úlohy.
- **Ruční běh:** stejné shrnutí a 2–3 konkrétní další kroky.
