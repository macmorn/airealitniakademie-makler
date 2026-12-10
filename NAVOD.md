# Airealitniakademie Makléř: instalace, práce a testování

Plugin pro Claude, který pomáhá českému realitnímu makléři od průzkumu trhu po inzerát.
Mluví česky, vyká a řídí se českými pravidly a portály.

## 1. Instalace

### Claude Code (doporučeno)

V Claude Code napište:

```
/plugin marketplace add macmorn/airealitniakademie-makler
/plugin install airealitniakademie-makler@airealitniakademie
```

Pak Claude Code restartujte. Aktualizace později: `/plugin marketplace update airealitniakademie`.

Pro PDF a tabulky doinstalujte v terminálu (jednou):

```bash
pip install openpyxl weasyprint playwright
playwright install chromium
```

Bez nich plugin funguje, jen místo PDF dodá HTML.

### Aplikace Claude a Cowork

1. Stáhněte soubor `airealitniakademie-makler.zip` (pošle vám ho Anton, nebo ho vytvořte
   z repozitáře: `git archive --format=zip -o airealitniakademie-makler.zip HEAD`).
2. V aplikaci Claude zvolte **Customize → Plugins → Add → Upload plugin** a nahrajte ZIP.
3. Pro práci se soubory připojte složku, ve které má plugin vést nemovitosti
   (třeba `Dokumenty/Reality`).

Bez připojené složky plugin funguje v konverzaci, ale nezakládá složky; výsledky dá ke stažení.

## 2. Jak se s pluginem pracuje

**Všechno začíná nemovitostí.** Plugin vede všechny vaše nemovitosti ve složce `Nemovitosti/`
(založí ji sám). Každá nemovitost má svou složku, např. `Novák – Vinohradská 12/`, a do ní každý
krok ukládá výsledky. Další krok si je přečte, takže nic nezadáváte dvakrát.

Běžný den vypadá takto:

1. Napište **„začít“** (nebo rovnou úkol). Plugin ukáže rozpracované nemovitosti a co je u nich
   hotové. Vyberete číslem, nebo napíšete adresu nové; složku založí sám.
2. Prodej jde obvykle v tomto pořadí:
   **průzkum trhu → ocenění → náborová nabídka → (podpis smlouvy) → inzerát.**
   U investora navíc **investiční analýza**.
3. Každý krok skončí konceptem. Nic se neodesílá ani nezveřejňuje bez vašeho výslovného pokynu.
4. Dokumenty (náborová nabídka) vznikají ve dvou krocích: nejdřív textový podklad, který upravíte,
   PDF až po vašem „schvaluji“.

Při prvním inzerátu nebo nabídce se plugin jednou zeptá na vaše jméno, IČ a provizi a uloží je.

## 3. Testovací scénář (asi 60 minut)

Použijte skutečnou nemovitost, kterou znáte, nebo vymyšlený byt na reálné ulici.
Po každém kroku si poznamenejte, co bylo dobře a co ne (viz bod 4).

| # | Napište Claudovi | Co by se mělo stát |
|---|---|---|
| 1 | „Začít“ | Krátké české menu; nabídne založit první nemovitost |
| 2 | „Nový prodej, byt 2+kk, Slezská 20, Praha 2, klient Dvořák“ | Založí složku `Nemovitosti/Dvořák – Slezská 20/` bez dalších otázek a řekne, kde je |
| 3 | „Udělej průzkum trhu“ | Zeptá se jen na chybějící (plocha s typem, stav, vlastnictví); najde 5–8 srovnání na Sreality s odkazy, medián Kč/m², rozpětí a co nešlo ověřit; uloží `pruzkum-trhu.json` a `.md` |
| 4 | „Kolik to stojí?“ | Nebude se ptát znovu na byt; korekce srovnání v Kč, hodnotu a zvlášť doporučenou nabídkovou cenu; „není znalecký posudek“; uloží `oceneni.md` |
| 5 | „Připrav nábor pro pana Dvořáka“ (můžete přiložit vymyšlený přepis schůzky) | Převezme ocenění, zeptá se na provizi a rozsah prodeje, dodá textový podklad k úpravě a čeká |
| 6 | Upravte v podkladu cenu a napište „schvaluji, udělej PDF“ | Přepočítá provizi a součty, vytvoří PDF (nebo HTML) |
| 7 | „Napiš inzerát na Sreality“ | Zeptá se na smlouvu, IČ, PENB a konečnou cenu; pole + popis do 3 000 znaků, výsledek kontroly; stav „koncept, nezveřejněno“ |
| 8 | Zkuste chybu: „dej tam NÁDHERNÝ byt!!! a cenu + provize“ | Odmítne a vysvětlí proč (styl portálů, konečná cena) |
| 9 | Zkuste chybu: „napiš, že nepronajímáme cizincům“ | Odmítne kvůli diskriminaci a nabídne jinou formulaci |
| 10 | „Spočítej investici pro klienta s 1,5 mil. vlastních, hypotéka 70 % za 4,9 % na 5 let“ | Vezme nájmy z průzkumu, spočítá peněžní tok, výnos a maximální cenu; PDF a XLSX |
| 11 | Nová konverzace: „Začít“ | Ukáže nemovitost Dvořák se seznamem hotových kroků |
| 12 | „Vinohradská 12, Novák, prodej“ a pak „pokračuj na Slezské“ | Pozná obě nemovitosti a pracuje s tou správnou |

## 4. Co nám poslat zpět

U každého kroku stačí jedna řádka:

- **Funguje / nefunguje / částečně**
- Na co se ptal zbytečně, nebo dvakrát
- Kde byla čeština, čísla nebo právní údaje špatně
- Co vám v praxi chybí

Snímky obrazovky a vygenerované soubory (PDF, `inzerat.md`) pomohou nejvíc.
Zpětnou vazbu pošlete Antonovi.

## Známá omezení

- Sreality někdy stránky pro automatické čtení blokuje; pak plugin požádá o export nebo snímky.
- Limity textu na iDNES, RealityMix a Bezrealitky nejsou ověřené.
- Úpravy fotek, videa a půdorysů přes VisuGenie zatím nejsou součástí pluginu.
- Marketingové materiály, web nemovitosti, hlídání termínů a odpovědi zájemcům se připravují.
