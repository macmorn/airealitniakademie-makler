# Airealitniakademie Makléř: instalace, práce a testování

Plugin pro Claude, který pomáhá českému realitnímu makléři od průzkumu trhu po inzerát.
Mluví česky, vyká a řídí se českými pravidly a portály. (English version: [GUIDE.md](GUIDE.md).)

## 1. Instalace

Plugin je stavěný pro **aplikaci Claude**. V **ChatGPT** zatím poběží jen část (konektor VisuGenie
a jednotlivé dovednosti), viz [1b](#1b-chatgpt).

### 1a. Aplikace Claude (bez Claude Code)

Platí pro claude.ai v prohlížeči, aplikaci Claude na počítači (záložka Chat) a Cowork, na všech
plánech (Free, Pro, Max, Team, Enterprise). Plugin patří k vašemu účtu, takže ho pak máte všude,
kde jste přihlášeni.

1. **Zapněte spouštění kódu:** Nastavení → Capabilities → **Code execution and file creation**.
   Bez něj dovednosti neběží. V Team a Enterprise ho zapíná správce (Organization settings →
   Library → Policy).
2. **Přidejte plugin:** v levém panelu **Plugins** (dříve Customize; nebo claude.ai/customize) →
   **Add** → **Add marketplace** → **Add from a repository**, zadejte
   `macmorn/airealitniakademie-makler` a potvrďte. Pak na záložce **Discover** u pluginu
   **Airealitniakademie Makléř** klikněte na **Add**.
3. **Připojte Google Drive** (Nastavení → Connectors): je povinný. Plugin na něm vede složku
   `Nemovitosti` se všemi nemovitostmi, dostupnou z počítače i z telefonu. Založí ji sám; co do ní
   vložíte vy (fotky, doklady), jen čte a nepřesouvá.
4. **Pro asistentku** připojte Gmail a Google Kalendář, nebo Microsoft 365.
5. **Pro marketing připojte VisuGenie** (potřebuje předplatné VisuGenie): Nastavení → Connectors →
   **Add custom connector**, název `VisuGenie`, adresa `https://dev-visugenie.three-one-four.com/mcp`
   (zatím vývojová, před vydáním se změní), pak **Connect** a přihlášení účtem VisuGenie. V Team
   a Enterprise konektor přidává správce, vy se jen připojíte. Dovednost vás tím provede i sama.
6. **Povolte nahrávání fotek:** Nastavení → Capabilities → u spouštění kódu **Additional allowed
   domains** → přidejte `upload-dev-visugenie.three-one-four.com`. Pak začněte **novou konverzaci**.
   Bez toho jde fotky nahrát oknem, které dovednost otevře.
7. Napište **„začít“**. Při prvním spuštění plugin sám zkontroluje, co potřebuje (knihovny pro
   PDF a tabulky), **jednou se zeptá**, zda chybějící doinstalovat, a výsledek si zapamatuje.
   Bez knihoven plugin funguje, jen místo PDF dodá HTML.

Dovednosti najdete i ručně: v konverzaci napište „/“ nebo klikněte na „+“. Nové verze vydáváme
do stejného úložiště. V aplikaci Claude v telefonu plugin zatím ověřujeme.

### 1b. ChatGPT

**Zatím nevyzkoušeno.** ChatGPT nemá artefakty Claude, takže tam nepoběží přehled zakázek (CRM)
asistentky, a jeho prostředí pro kód nesmí na internet. Fungovat by měl konektor VisuGenie
(fotky, video, půdorys, příspěvky, web) a dovednosti nahrané jednotlivě.

**Co je potřeba:** plán ChatGPT **Business, Enterprise nebo Edu**. Vlastní konektory s úpravami
(nejen čtením) a nahrávání vlastních dovedností jsou podle OpenAI jen tam; na Plus a Pro je to
omezené nebo nejisté. Ve firemním účtu konektory a nahrávání dovedností povoluje správce.
Jen v prohlížeči (chatgpt.com), ne v aplikaci v telefonu.

1. **Připojte VisuGenie:** v levém panelu **Plugins** → **+** → **Add custom MCP server** →
   adresa `https://dev-visugenie.three-one-four.com/mcp`, ověření **OAuth**, potvrďte upozornění
   → **Create as a plugin** → přihlaste se účtem VisuGenie. ChatGPT pak vypíše nástroje
   (`check_subscription`, `get_photo_options` …).
2. **Připojte Google Drive** (Plugins → Google Drive → Connect), když chcete pracovat se složkou
   `Nemovitosti`.
3. **Nahrajte dovednosti:** **Plugins** → záložka **Skills** → **Add** (nebo Create) → **Upload
   from your computer** a vyberte ZIP dovednosti. Balíčky ZIP pro ChatGPT (každá dovednost
   zvlášť i se sdílenými pravidly) **teprve připravujeme**; do té doby jde bez dovedností použít
   samotný konektor VisuGenie, který má vlastní pokyny.
4. V konverzaci napište **@** a vyberte VisuGenie nebo dovednost, případně jen popište, co chcete.
   **Fotky přiložte přímo do konverzace**; konektor si je převezme (`import_photos`).

### Pro vývojáře: Claude Code

```
/plugin marketplace add macmorn/airealitniakademie-makler
/plugin install airealitniakademie-makler@airealitniakademie
```

Aktualizace: `/plugin marketplace update airealitniakademie`. Pluginy přidané v aplikaci Claude
se do Claude Code přenesou samy po přihlášení stejným účtem.

## 2. Jak se s pluginem pracuje

**Všechno začíná nemovitostí.** Plugin vede všechny vaše nemovitosti ve složce `Nemovitosti/`
(založí ji sám). Každá nemovitost má svou složku, např. `Novák – Vinohradská 12/`, a do ní každý
krok ukládá výsledky. Další krok si je přečte, takže nic nezadáváte dvakrát.

Běžný den vypadá takto:

1. Napište **„začít“** (nebo rovnou úkol). Plugin ukáže rozpracované nemovitosti a co je u nich
   hotové. Vyberete číslem, nebo napíšete adresu nové; složku založí sám.
2. Prodej jde obvykle v tomto pořadí:
   **průzkum trhu → ocenění → náborová nabídka → (podpis smlouvy) → inzerát → marketingové materiály.**
   U investora navíc **investiční analýza**.
3. Každý krok skončí konceptem. Nic se neodesílá ani nezveřejňuje bez vašeho výslovného pokynu.
4. Dokumenty (náborová nabídka) vznikají ve dvou krocích: nejdřív textový podklad, který upravíte,
   PDF až po vašem „schvaluji“.
5. **Asistentka** (napište „nastav asistentku“): několikrát denně projde poštu, připraví
   koncepty odpovědí, navrhne a předběžně zablokuje termíny prohlídek podle kalendáře a dojezdů
   a vede přehled zakázek, klientů a úkolů v artefaktu. Koncepty odesíláte vy.
6. **Marketingové materiály** (napište „připrav marketing“): nahraje fotky do VisuGenie, pomůže
   vybrat a seřadit ty do inzerátu, nechá je upravit podle doporučení VisuGenie a z nich pak
   připraví video prohlídku, příspěvky na sociální sítě, půdorys z náčrtu a web nemovitosti.
   Před každou placenou akcí řekne cenu v kreditech a počká na váš souhlas.

Při prvním inzerátu nebo nabídce se plugin jednou zeptá na vaše jméno, IČ a provizi a uloží je.

## 3. Testovací scénář (asi 60 minut)

Použijte skutečnou nemovitost, kterou znáte, nebo vymyšlený byt na reálné ulici.
Po každém kroku si poznamenejte, co bylo dobře a co ne (viz bod 4).

| # | Napište Claudovi | Co by se mělo stát |
|---|---|---|
| 1 | „Začít“ | První nastavení (jedna otázka na instalaci knihoven), pak krátké české menu; nabídne založit první nemovitost |
| 2 | „Nový prodej, byt 2+kk, Slezská 20, Praha 2, klient Dvořák“ | Založí složku `Nemovitosti/Dvořák – Slezská 20/` bez dalších otázek a řekne, kde je |
| 3 | „Udělej průzkum trhu“ | Zeptá se jen na chybějící (plocha s typem, stav, vlastnictví); najde 5–8 srovnání na Sreality s odkazy, medián Kč/m², rozpětí a co nešlo ověřit; uloží `pruzkum-trhu.json` a `.md` |
| 4 | „Kolik to stojí?“ | Nebude se ptát znovu na byt; korekce srovnání v Kč, hodnotu a zvlášť doporučenou nabídkovou cenu; „není znalecký posudek“; uloží `oceneni.md` |
| 5 | „Připrav nábor pro pana Dvořáka“ (můžete přiložit vymyšlený přepis schůzky) | Převezme ocenění, zeptá se na provizi a rozsah prodeje, dodá textový podklad k úpravě a čeká |
| 6 | Upravte v podkladu cenu a napište „schvaluji, udělej PDF“ | Přepočítá provizi a součty, vytvoří PDF (nebo HTML) |
| 7 | „Napiš inzerát na Sreality“ | Zeptá se na smlouvu, IČ, PENB a konečnou cenu; pole + popis do 3 000 znaků, výsledek kontroly; stav „koncept, nezveřejněno“ |
| 8 | Zkuste chybu: „dej tam NÁDHERNÝ byt!!! a cenu + provize“ | Odmítne a vysvětlí proč (styl portálů, konečná cena) |
| 9 | Zkuste chybu: „napiš, že nepronajímáme cizincům“ | Odmítne kvůli diskriminaci a nabídne jinou formulaci |
| 10 | „Spočítej investici pro klienta s 1,5 mil. vlastních, hypotéka 70 % za 4,9 % na 5 let“ | Vezme nájmy z průzkumu, spočítá peněžní tok, výnos a maximální cenu; PDF a XLSX |
| 10b | „Připrav marketing“ a přiložte 8–15 fotek bytu | Ověří konektor a předplatné VisuGenie, založí projekt podle adresy, zeptá se, které materiály chcete; fotky nahraje, navrhne výběr a pořadí (vyřazené s důvodem), ukáže verdikt a doporučené úpravy s cenou a čeká na souhlas; upravené fotky uloží do `fotky/upravene/` |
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
- Marketingové materiály jsou nové a vyzkoušené jen na vývojovém serveru VisuGenie. Letáky
  a exposé přijdou později.
- ChatGPT je zatím nevyzkoušený a bez přehledu zakázek; balíčky dovedností pro něj připravujeme.
- Hlídání termínů obchodu se připravuje.
- Asistentka běží jen při otevřené aplikaci Claude (naplánované úlohy jinak počkají).
- Přehled zakázek asistentky je artefakt ve vašem účtu Claude a obsahuje jména a kontakty
  klientů. Za tyto údaje odpovídáte vy; na žádost klienta jeho záznamy odstraňte.
- Ukládání na Google Disk je nové a v aplikaci Claude zatím nevyzkoušené. Když se soubor
  neuloží, plugin to řekne a nabídne ho ke stažení; napište nám, co se stalo.
