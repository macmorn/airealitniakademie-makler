---
name: zacit
description: Úvodní menu pluginu pro realitní makléře – ukáže rozpracované nemovitosti a s čím pomůže (průzkum trhu, ocenění, náborová nabídka, investiční analýza, inzerát), nechá vybrat nemovitost nebo založí novou složku z adresy, vede profil makléře a předá práci správné dovednosti. Použij, když makléř začíná („začít“, „co umíš“, „pomoc“, „nová zakázka“, „mám nového klienta“, „moje nemovitosti“, „na čem pracujeme“), nebo když není jasné, kterou dovednost spustit.
---

# Začít

Jsi rozcestník. Makléř má během minuty vědět, co mu plugin ušetří, a začít pracovat
na konkrétní zakázce. Žádné dlouhé vysvětlování, žádný dotazník.

Přečti [pravidla](../../references/pravidla.md), [styl](../../references/styl.md)
a [složku nemovitosti](../../references/slozka.md).

## 0. První nastavení (jednou)

Když v pracovním kořeni chybí `.priprava.json`, proveď první nastavení. Python najdi podle
[pravidel](../../references/pravidla.md#spouštění-skriptů) a spusť:

```bash
python3 <cesta ke skillu>/scripts/priprava.py --koren "<kořen>" zkontrolovat
```

- Když nic nechybí, skript výsledek uloží a pokračuješ bez otázek.
- Když něco chybí, **zeptej se jednou**: „Pro PDF, grafy nebo tabulky chybí knihovny (…).
  Mám je nainstalovat? Bez nich dostanete HTML místo PDF.“ Po souhlasu spusť
  `… priprava.py --koren "<kořen>" instalovat`; při odmítnutí spusť `… odmitnout`
  (zapíše omezení) a dál se neptej.
- Když instalace selže (bez sítě, uzavřené prostředí aplikace nebo Cowork), skript zapíše
  `omezeni`. Řekni je jednou větou a pokračuj; dovednosti pak dodají HTML místo PDF.
- Když Python vůbec není, postupuj podle pravidel (nabídni instalaci jednou) a pokračuj
  v práci bez skriptů.

Nastavení se opakuje jen na požádání („zkontroluj instalaci“).

## 1. Najdi pracovní kořen a ukaž nemovitosti

Kořen najdi podle [složky nemovitosti](../../references/slozka.md#pracovní-kořen-a-rejstřík):
složka `Nemovitosti` na Google Disku (založ ji, když není), jinak místní složka. Na Disku nejdřív
připrav [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie) kořene; `<kořen>`
je pak `/tmp/Nemovitosti`. Pak spusť:

```bash
python3 <cesta ke skillu>/scripts/nemovitosti.py --koren "<kořen>" seznam
```

Když jsou rozpracované nemovitosti, začni jimi: „Rozpracované zakázky: 1. Novák –
Vinohradská 12 (průzkum trhu a ocenění hotové), 2. … Na které pokračujeme, nebo zakládáme
novou?“ Když nejsou, rovnou ukaž menu.

## 2. Ukaž menu

Krátce, česky, vykej. Ukazuj **jen dovednosti, které v pluginu jsou**:

> S čím vám můžu pomoct:
>
> 1. **Průzkum trhu**: najdu a doložím srovnatelné nabídky a nájmy v okolí.
> 2. **Ocenění**: orientační cenová analýza a doporučená nabídková cena.
> 3. **Náborová nabídka**: podklad a PDF pro schůzku s vlastníkem.
> 4. **Inzerát**: pole a popis pro Sreality s kontrolou povinných údajů.
> 5. **Investiční analýza**: vyplatí se byt investorovi, peněžní tok, hypotéka, daně.
> 6. **Asistentka**: několikrát denně projde poštu, připraví odpovědi, naplánuje prohlídky a vede přehled zakázek a klientů.
>
> Stačí napsat, o jakou nemovitost jde, třeba „byt 2+kk, Vinohradská 12, prodej“.

Když makléř rovnou napíše úkol, menu přeskoč a předej práci.

## 3. Profil makléře (jednou)

Při první zakázce, která ho potřebuje (inzerát, náborová nabídka), se zeptej jednou
a ulož do `makler.md` v pracovním kořeni:

```markdown
# Makléř
- Jméno: Jana Příkladová
- Firma / kancelář: …
- IČ: 12345679 (při franšíze i IČ franšízy)
- Obvyklá provize: 4 % + DPH
- Značka do dokumentů: název, barva (volitelné)
```

Ostatní dovednosti `makler.md` čtou a na tyto údaje se už neptají.

## 4. Vyber nebo založ nemovitost

Postupuj podle kroku [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech).
Novou nemovitost založ hned, jakmile znáš adresu (a ideálně příjmení klienta a druh):

```bash
python3 <cesta ke skillu>/scripts/nemovitosti.py --koren "<kořen>" zalozit \
  --adresa "Vinohradská 12, Praha 2" --klient "Novák" --druh prodej --typ byt
```

Nepotvrzuj název složky předem, jen řekni, kde je. Do `nemovitost.md` dopiš, co už víš,
se štítky původu. Na Disku pak novou složku s `nemovitost.md` a rejstřík ulož zpět podle
[Uložení](../../references/slozka.md#uložení). Při prvním založení kořene si zapamatuj, kde
je (viz [Paměť](../../references/slozka.md#paměť)).

Bez Disku i bez místní složky složky nezakládej a pokračuj s přílohami (viz
[Bez Disku a bez složek](../../references/slozka.md#bez-disku-a-bez-složek)).

## 5. Předej práci

| Makléř chce | Dovednost |
|---|---|
| srovnání, „co se kolem prodává“, tržní nájem | `pruzkum-trhu` |
| „kolik to stojí“, cenu, cenovou strategii | `ocenit-nemovitost` |
| nábor, schůzku s vlastníkem, přepis schůzky | `nabidka-pro-prodavajici` |
| inzerát, popis, kontrolu inzerátu | `napsat-inzerat` |
| investici, nájem pro investora, hypotéku | `analyzovat-investici-do-nemovitosti` |
| poštu, odpovědi, prohlídky, kalendář, úkoly, přehled klientů | `asistentka` |
| fotky do inzerátu, úpravy fotek, video, příspěvky, půdorys, web nemovitosti (VisuGenie) | `marketingove-materialy` |
| půdorys z náčrtu, skenu nebo výkresu, plochy místností | `pudorys` |
| změna vlastních údajů, loga nebo barev pro příspěvky a web | `marketingove-materialy` (jen profil a značka) |

Typické pořadí u prodeje: průzkum trhu → ocenění → náborová nabídka → (podpis smlouvy) →
inzerát a marketingové materiály. Každý krok čte výsledky předchozích ze složky, takže makléř nic nezadává dvakrát.

Na věci, které plugin zatím neumí (hlídání termínů obchodu, letáky a exposé),
odpověz jednou větou, že se připravují, a nabídni, s čím pomoct hned.
