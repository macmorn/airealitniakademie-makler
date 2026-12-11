---
name: nabidka-pro-prodavajici
description: Náborová nabídka pro vlastníka nemovitosti – tržní ocenění, cenová strategie, varianty rozsahu prodeje, návaznost obchodů a nabídka služeb realitní kanceláře; nejdřív editovatelný textový podklad, po schválení A4 PDF. Použij, když makléř chystá nábor nebo schůzku s majitelem, chce „připrav mi nábor“, „podklad pro klienta“, „udělej z toho nabídku na prodej“, prezentaci pro vlastníka, nebo zpracovat přepis schůzky s majitelem. Cenu počítá přes ocenit-nemovitost a pruzkum-trhu, nikdy vlastní metodou. Není to znalecký posudek.
---

# Náborová nabídka pro prodávajícího

Dokument má tři úkoly: obhájit cenu, snížit vnímané riziko transakce a odůvodnit odměnu
kanceláře. Není to znalecký posudek a nikdy se tak nesmí tvářit.

Než začneš, přečti [pravidla](../../references/pravidla.md), [styl](../../references/styl.md)
a [složku nemovitosti](../../references/slozka.md).

**Nejdřív urči nemovitost** podle kroku [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech):
najdi ji, nech makléře vybrat ze seznamu, nebo ji založ z adresy skriptem
`../zacit/scripts/nemovitosti.py`. Na Google Disku pracuj v [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie).
Teprve pak čti a ptej se. **Každý výstup hned ulož** podle [Uložení](../../references/slozka.md#uložení)
(`zaznamenat … --vystup nabidka`).

Práce běží ve fázích: **nejdřív textový podklad, který makléř upraví, PDF až po schválení.**
Prezentace se generuje z podkladu, ne z rozhovoru. Makléř zná nemovitost líp a v podkladu
opraví, co jsi odhadl špatně.

## Fáze 0 · Přečti, co je k dispozici

Projdi složku nemovitosti (`nemovitost.md`, `doklady/`, fotky, `pruzkum-trhu.json`,
`oceneni.md`) a přílohy. Když chybí něco zásadního, zeptej se jednou:

> Co k té nemovitosti ještě máte? Hodí se list vlastnictví, fotky, půdorys a zápis nebo
> přepis schůzky s vlastníkem. Pošlete, co máte, zbytek doplníme.

**Přečti všechno dřív, než se na cokoli zeptáš.**

| Zdroj | Co z něj bereš |
|---|---|
| List vlastnictví | čísla jednotek, k. ú., LV, podíly na společných částech, zástavy, omezení, vlastníci |
| Výpisy vedlejších jednotek | sklep, garáž, spoluvlastnické podíly |
| `pruzkum-trhu.json`, `oceneni.md` | srovnání, rozpětí, bodový odhad, nabídková cena |
| Cenový report od makléře | další pohled na cenu (Kč/m², počet srovnání, datum, plocha) |
| Fotografie | stav, vybavení, co použít na titulní stranu |
| **Přepis schůzky** | motivace, termíny, návazné obchody, co vlastník chce a čeho se bojí, provize |

Přepis schůzky je nejcennější vstup. Vytěž z něj i to, co nikdo neřekl přímo (kdo tlačí
na termín, zda je prodej navázaný na jinou koupi, co si chce vlastník nechat). Co si odvodíš,
ale nezaznělo výslovně, označ v podkladu **⚠ K OVĚŘENÍ**.

## Fáze 0b · Doptej se na zbytek

Jen na to, co chybí, v jedné tematické dávce, nejvýš šest otázek; ostatní dej do sekce
*Otázky na vlastníka*:

1. **Nemovitost:** dispozice, plochy s typem, patro, stav, vybavení, venkovní prostory, PENB.
2. **Rozsah prodeje:** prodává se všechno, nebo si vlastník něco nechává (varianty A/B/C)?
3. **Cena:** má vlastník představu? Potřebuješ ji znát, i když ji nepoužiješ.
4. **Termíny a návaznosti:** kdy se chce vystěhovat, na co je prodej navázaný.
5. **Zakázka:** sazba provize, DPH, rozsah služeb, jméno makléře a IČ, značka kanceláře.

## Fáze 1 · Cena: spusť ocenění

Cenu nepočítáš sám. Když `oceneni.md` chybí nebo je starší než 60 dní, proveď postup
dovednosti `ocenit-nemovitost` v režimu „spouští jiná dovednost“ (ta si případně spustí
`pruzkum-trhu`). Na nic, co už víš, se znovu neptej. Z bloku **Výsledek** převezmi rozpětí,
bodový odhad, nabídkovou cenu a vedlejší jednotky.

Když makléř přinese vlastní cenový report, je to druhý pohled: zapiš ho do podkladu
vedle ocenění a vysvětli rozdíl. Nikdy zdroje neprůměruj.

## Fáze 2 · Sestav podklad

1. Přečti [strukturu a styl dokumentu](references/struktura-a-styl.md).
2. Sestav `nabidka/cisla.json` podle [schématu](references/schema-cisel.md).
3. Pusť kontrolu a chyby oprav dřív, než něco ukážeš:
   ```bash
   python3 <cesta ke skillu>/scripts/kontrola.py "<složka>/nabidka/cisla.json"
   ```
   Upozornění buď oprav, nebo v podkladu vysvětli.
4. Napiš `nabidka/podklad.md` podle [šablony](assets/podklad-sablona.md); výstup kontroly
   vlož do poslední sekce.
5. Předlož ho, v pár větách řekni, kde jsou největší nejistoty a co je k ověření,
   a **skonči**. Čekej, až makléř podklad projde.

## Fáze 3 · Zapracuj úpravy

Načti upravený podklad znovu; **od teď je zdrojem pravdy**. Když se změnila cena, přepiš
`cisla.json` a pusť kontrolu znovu: ruční změna jedné ceny rozbije součty, balíček i provizi.
Změny odvozených čísel ukaž předem: „Snížení nabídkové ceny na X posune provizi na Y
a balíček na Z, souhlasí?“ Když makléř změní hodnotu (ne jen strategii), zapiš to i do
`oceneni.md` jako jeho rozhodnutí.

## Fáze 4 · PDF

Až po výslovném schválení.

1. Zkopíruj `assets/report.css` do `nabidka/` vedle HTML.
2. Postav HTML podle `assets/sablona.html`. Nepoužité stránky vynech, patičky přečísluj.
3. Fotky odkazuj relativně; na titulní stranu nejlepší fotku interiéru.
4. Značku kanceláře nastav v `:root` CSS a v `.brand-logo-text`; bez značky nech neutrální.
5. Sestav: `python3 <cesta ke skillu>/../zacit/scripts/pdf.py nabidka/oceneni.html nabidka/oceneni.pdf`
   (zkusí Playwright, Chrome v systému a WeasyPrint; když skončí kódem 2, předej HTML a řekni to).
6. Podívej se na výsledek: převeď stránky na obrázky (`pdftoppm -png -r 70 …`, je-li k dispozici)
   nebo PDF otevři nástrojem pro čtení a **prohlédni ho**: přetečený text,
   useknuté tabulky, rozbitá diakritika. Stránka má pevnou výšku 297 mm; když se obsah nevejde,
   zkrať text.
7. Předej PDF i podklad; podklad je verze, ze které se příště edituje.

## Co dokument nesmí obsahovat

- **Údaje z LV, které v podkladech nejsou.** Zástavy, břemena, čísla vkladů: buď z výpisu,
  nebo vůbec.
- **Bez disclaimeru na titulní straně:** „Orientační tržní ocenění pro účely stanovení
  prodejní strategie. Nejde o znalecký posudek.“ zůstává vždy.
- **Nabídkové ceny vydávané za realizované.** U každého zdroje z inzerátů to musí být napsané.
- **Garantované termíny.** Harmonogram je pracovní scénář; budoucí slovesa s výhradou.
- **Bez sekce Limity ocenění.** Nevynechává se nikdy.
- **Bez identifikace zprostředkovatele** (jméno nebo firma a IČ) v sekci služeb.

Při předání upozorni, že dokument obsahuje osobní údaje (jména vlastníků, úvěry): patří
vlastníkovi a kanceláři, ne do sdílené složky ani jako ukázka jiným klientům.

## Když je zakázka jednodušší

Běžný prodej jedné jednotky bez příslušenství a návaznosti vyjde na 5 stran a je to správně.
Nepřidávej varianty ani harmonogram jen proto, že na ně šablona má místo.

## Soubory

- `references/struktura-a-styl.md` – stránka po stránce, jak psát, slovník obratů.
- `references/schema-cisel.md` – tvar `cisla.json`.
- `assets/podklad-sablona.md` – editovatelný podklad.
- `assets/sablona.html`, `assets/report.css` – tisková grafika.
- `scripts/kontrola.py` – kontrola aritmetiky; pouštěj před podkladem i po úpravách.
- `../zacit/scripts/pdf.py` – HTML → A4 PDF, sdílené všemi dovednostmi.
- Metodika ocenění je jen jedna: `../ocenit-nemovitost/references/metody.md`.
