---
name: analyzovat-investici-do-nemovitosti
description: Investiční analýza nemovitosti v ČR ve dvou krocích – nejdřív jednou připraví kartu nemovitosti (tržní nájem a cena, varianty rekonstrukce, provozní náklady, výnos bez financování), potom nad ní pro každého investora spočítá cash flow, hypotéku, daně, XIRR, scénáře, maximální kupní cenu a vydá zpracovanou analýzu v PDF s grafy a upravitelný XLSX. Použij vždy, když jde o investici do bytu nebo nemovitosti na pronájem, výnosnost, cash flow, investiční hypotéku, „vyplatí se to koupit", kolik vydělá byt, kalkulačku investice, kartu nemovitosti, profil investora nebo porovnání investorů nad jednou nemovitostí – i když uživatel slovo analýza nepoužije a řekne třeba „spočítej mi to pro klienta s 1,5 mil.", „máme připravený byt, teď pro pana Nováka" nebo „kolik bude doplácet". Nepoužívej pro samotné ocenění (na to je ocenit-nemovitost) ani pro nábor prodávajícího (nabidka-pro-prodavajici). Also triggers in English for rental property investment analysis, cash-on-cash, cap rate and buy-to-let calculations in the Czech Republic.
---

# Investiční analýza nemovitosti (ČR)

Než začneš, přečti [pravidla](../../references/pravidla.md), [styl](../../references/styl.md)
a [složku nemovitosti](../../references/slozka.md). Výstupy ukládej do `investice/` ve složce nemovitosti.

**Nejdřív urči nemovitost** podle kroku [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech):
najdi ji, nech makléře vybrat ze seznamu, nebo ji založ z adresy skriptem
`../zacit/scripts/nemovitosti.py`. Na Google Disku pracuj v [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie).
Teprve pak čti a ptej se. **Každý výstup hned ulož** podle [Uložení](../../references/slozka.md#uložení)
(`zaznamenat … --vystup investice`).

Skill pracuje ve dvou krocích:

- **Krok A – karta nemovitosti** (jednou na nemovitost): všechno, co platí bez ohledu na kupujícího.
- **Krok B – analýza pro investora** (opakovaně): uživatel zadá jen parametry investora a dostane hotovou analýzu.

Výpočty vždy dělá skript `scripts/engine.py` – nikdy je nepočítej z hlavy, a souhrn, PDF i XLSX musí vycházet ze stejného běhu. Ty vedeš rozhovor, sháníš podklady, převádíš je do JSON a vysvětluješ výsledky.

Rozsah fáze 1: byt (případně dům) v osobním vlastnictví v ČR, dlouhodobý nájem, česká fyzická osoba (§ 9), hotovost nebo hypotéka, případná vstupní rekonstrukce, prodej na konci. U jiných případů (s.r.o., flip, krátkodobé ubytování, družstevní byt, výstavba) to hned na začátku řekni, spočítej jen to, co jde poctivě (např. provozní výnos a úvěr), a nepodporované části výslovně označ – nepoužívej bez úpravy model standardního nájmu.

## 0. Nejdřív se podívej do projektu – a neptej se na to, co tam je

Než položíš jakoukoli otázku, projdi v tomto pořadí:

1. Aktuální zprávu uživatele (má vždy přednost).
2. Složku nemovitosti (`nemovitost.md`, `pruzkum-trhu.json`, `oceneni.md`, `investice/`) a soubory a instrukce projektu: hotové karty (`karta-*.json`), profily investorů (`profil-*.json`), inzeráty, fotky, půdorysy, podklady SVJ, nájemní smlouvy, výchozí parametry (obvyklá sazba, správce, značka do reportu).
3. Předchozí konverzace v projektu a uloženou paměť, pokud jsou k dispozici (vyhledávání v historii chatů).
4. Přílohy v aktuální konverzaci.

Pravidla:

- Údaj, který v projektu je, převezmi a neptej se na něj. V analýze uveď zdroj (např. „kapitál – profil investora Novák z 2. 10. 2026").
- Před výpočtem vypiš jedním krátkým blokem, co jsi převzal, a pokračuj bez čekání na potvrzení. Uživatel může cokoli opravit dodatečně.
- Ptej se jen na **chybějící povinné** údaje nebo když si zdroje **odporují** (dvě různé ceny, dva profily téhož investora) – pak ukaž obě hodnoty a nech vybrat.
- Tržní data, sazby a pravidla starší než ~60 dní použij, ale označ je jako možná neaktuální a nabídni ověření. Údaje investora používej, dokud je nezmění.
- Pokud hotová karta dané nemovitosti existuje, krok A znovu nespouštěj – jen nabídni aktualizaci.
- Nikdy netvrď, že jsi četl soubor, inzerát nebo stránku, ke které jsi neměl přístup.

## 1. Který krok spustit

| Situace | Postup |
| --- | --- |
| Podklady k nemovitosti, žádná karta | Krok A. Pokud už uživatel dal i parametry investora, po kartě rovnou pokračuj krokem B. |
| Hotová karta (v projektu / příloze) + parametry investora | Krok B bez otázek na nemovitost. |
| Hotová karta, žádný investor | Ukaž přehled karty a zeptej se na povinné minimum profilu (oddíl 3). |
| Jen „kolik by to vynášelo" bez konkrétní nemovitosti | Vysvětli, co je potřeba, a nabídni šablonu karty (`assets/sablona-karty.md`). |
| Více investorů / variant | Pro každého samostatný běh kroku B nad stejnou kartou, nakonec srovnávací tabulka v chatu nebo v reportu. |

## 2. Krok A – karta nemovitosti

1. **Sesbírej podklady** (co karta obsahuje, viz `references/karta-a-profil.md`, katalog nákladů v `references/naklady-katalog.md`). Z fotek odhaduj jen viditelný stav a rozpětí rozpočtu; skryté vady nepotvrzuj.
2. **Tržní podklady z průzkumu trhu.** Nájmy a nabídkové ceny nehledáš sám: když `pruzkum-trhu.json` chybí, nemá nájmy, nebo je starší než 60 dní, proveď postup dovednosti `pruzkum-trhu` s druhem „obojí“ (bez nových otázek, profil už máš). Ze souhrnu převezmi nájem za m² a nabídkové ceny jako **rozpětí** nízký / základní / vysoký a zdůvodni je. Hodnotu dnes a po dokončení vezmi z `oceneni.md` (případně spusť `ocenit-nemovitost` v režimu „spouští jiná dovednost“). Nabídky neprezentuj jako realizované prodeje a nepoužívej automatickou slevu z inzerátů. Růst a neobsazenost zapiš jako rozpětí se zdůvodněním. Malý vzorek = širší rozpětí a poznámka do `chybejici`.
3. **Varianty záměru**, které dávají smysl (např. bez úprav / lehká / kompletní rekonstrukce) – každá s rozpočtem, vybavením, odstávkou, nájmem a hodnotou po dokončení.
4. **Ověř česká pravidla** k dnešku podle `references/ceska-pravidla.md` (poplatky katastru, daň z nemovitých věcí; zrušená daň z nabytí se nepřidává).
5. Zapiš kartu jako JSON podle `assets/priklad-karta.json` a spusť:
   ```bash
   python3 <cesta ke skillu>/scripts/engine.py karta karta-<slug>-<YYYY-MM-DD>.json
   ```
   Skript vrátí ukazatele bez financování pro každou variantu a varování (stáří dat, málo srovnání, chybějící pole).
6. **Výstup kroku A:** soubor karty `.json` + krátký čitelný přehled `.md` (identifikace, stav, varianty s rozpočty, rozpětí nájmu a ceny se zdroji, hrubý a čistý provozní výnos, chybějící údaje). Nabídni uložení obou souborů do projektu.

Karta nikdy neobsahuje nic o kupujícím – žádný kapitál, úvěr, daňový režim ani cíle. Pravidlo: co by bylo stejné pro dva různé kupující, patří do karty.

## 3. Krok B – analýza pro investora

### Povinné minimum profilu

| Pole | Když chybí |
| --- | --- |
| Vlastní kapitál k dispozici | **povinné – zeptej se** |
| Kupní cena (vyjednaná/uvažovaná) | inzerovaná cena z karty |
| Varianta záměru | základní varianta karty |
| Financování (LTV nebo částka, sazba, fixace, splatnost) | bez úvěru; u úvěru bez sazby se zeptej |
| Daně (FO § 9, sazba 15/23 %, metoda) | FO § 9, 15 %, porovnat paušál a skutečné výdaje |
| Horizont držení | 10 let |
| Kritéria (max. doplatek, min. XIRR, min. DSCR) | bez kritérií → vyhodnocení bez verdiktu |
| Rezerva | 3 měsíce provozu a splátek |
| Správa | vlastní |

Profil může přijít jako vyplněná šablona (`assets/sablona-profilu.md`) nebo volný text („1,5 mil. vlastních, hypo 70 % za 4,9 % na 5 let, FO, 10 let, max. doplatek 2 000"). Převeď ho do JSON podle `assets/priklad-profil.json`. Úpravy karty jen pro tohoto investora (jiný rozpočet, jiný nájem) dej do `prepisy` jako `"cesta.v.karte": hodnota` (varianty se adresují jejich `id`, např. `"varianty.lehka.rekonstrukce": 420000`) – karta samotná se nemění.

### Výpočet a výstupy

```bash
python3 <cesta ke skillu>/scripts/engine.py analyza karta.json profil.json -o vysledky.json
python3 <cesta ke skillu>/scripts/report.py vysledky.json -o analyza.html --pdf analyza.pdf [--znacka "Název"] [--barva "#1F4E79"]
python3 <cesta ke skillu>/scripts/export_xlsx.py vysledky.json -o model.xlsx
```

PDF dělá sdílený `zacit/scripts/pdf.py` (Playwright, Chrome v systému nebo WeasyPrint); když neprojde nic, `report.py` skončí s chybou, HTML je ale hotové – dodej HTML a řekni to. Skript `engine.py` při chybějících povinných údajích skončí se seznamem – doptej se jen na ně.

Vzorce v XLSX přepočítej, pokud máš k dispozici LibreOffice nebo dovednost pro tabulky (např. `soffice --headless --convert-to xlsx`); jinak řekni, že se přepočtou při otevření v Excelu.

Před odevzdáním zkontroluj:
- Po přepočtu nemá XLSX chyby a sloupec „Vzorec" v listu Přehled odpovídá sloupci „Skript".
- Otevři PDF (převeď 1–2 stránky na obrázek) a zkontroluj, že grafy a tabulky nejsou rozbité.
- Výchozí hodnoty a přepisy jsou v reportu vypsané.

**Do chatu napiš krátké shrnutí** (ne celý report): verdikt jednou větou, 4–6 klíčových čísel (vklad, měsíční přebytek či doplatek, roční výnos vlastních peněz, maximální kupní cena, krytí splátek nájmem, čistě při prodeji – zkratky vždy s vysvětlením), 2–3 největší rizika nebo podmínky, co bylo převzato z projektu a co nahrazeno výchozí hodnotou. Soubory předej uživateli (PDF jako hlavní výstup, XLSX a HTML jako přílohy) a nabídni uložení profilu do projektu.

Značka a barva reportu: použij je, pokud jsou v instrukcích projektu nebo je uživatel zadá; jinak neutrální report bez značky.

## 4. Jazyk: minimum anglicismů

Piš česky a srozumitelně i pro investora, který není finančník. Platí pro chat, kartu, shrnutí i report.

- Kde existuje běžný český výraz, použij ho: peněžní tok (ne cash flow), čistý provozní příjem (ne NOI), krytí splátek (ne DSCR), roční výnos vlastních peněz (ne XIRR/IRR), čistá současná hodnota (ne NPV), poměr úvěru k hodnotě (ne LTV), ustálený rok (ne stabilizovaný / stabilized), výnos (ne yield), rozpětí (ne range), scénář nepříznivý (ne worst case), oprava a zhodnocení (ne capex), prodej/ukončení (ne exit).
- Když anglický výraz nebo zkratku použít musíš (je zavedená, banka ji tak píše, investor ji zná), **vždy hned za ni napiš krátké české vysvětlení** – v závorce nebo za pomlčkou, při každém prvním výskytu v odpovědi i v každém novém dokumentu. Příklad: „DSCR 0,89 (čistý příjem z nájmu pokryje jen 89 % splátek úvěru)".
- V tabulkách a dlaždicích dávej český název na první místo a zkratku do závorky: „Krytí splátek (DSCR)".
- Report obsahuje oddíl „Vysvětlení pojmů" – při přidání nového ukazatele ho doplň i tam (seznam `SLOVNICEK` v `scripts/report.py`).
- Nepřekládej vlastní jména, názvy produktů a zákonné pojmy (např. „§ 9 ZDP", „SVJ", „PENB").

## 5. Jak číst a vysvětlovat výsledky

Metodika a definice ukazatelů jsou v `references/metodika-vypoctu.md` – přečti ji, než budeš výsledky vysvětlovat nebo měnit předpoklady. Klíčové zásady:

- Odděluj **hotovost, ekonomický výsledek a daň**. Růst ceny není příjem na účtu; splátka jistiny je odtok hotovosti, ale snižuje dluh.
- **Rezerva není náklad**, kauce a zálohy na služby nejsou výnos, paušál ani odpisy nejsou platba.
- Verdikt („odpovídá kritériím" / „odpovídá jen za podmínek" / „neodpovídá" / „nedostatek dat" / „bez kritérií") vychází z kritérií investora, ne z univerzálních tržních pravidel.
- Daň je **orientační** (přičitatelná investici, zadanou sazbou, ztráta se jen převádí). Vždy doporuč ověření s daňovým poradcem; úvěr s bankou (ČNB: investiční hypotéka LTV 70 %, DTI 7 od 1. 4. 2026).
- Když zásadní data chybí, dej předběžné rozpětí a neoznačuj ho za hotovou prověrku.
- Nepoužívej formulace typu „garantovaný výnos" ani investiční doporučení – jde o modelový výpočet.

## 6. Úpravy na přání

- „Co když…" (jiná sazba, nájem, cena, horizont): uprav profil nebo `prepisy`, spusť znovu a ukaž rozdíl proti předchozímu běhu.
- Vlastní stresové scénáře: `profil.scenare` nebo `--scenare soubor.json` – klíče a parametry viz `references/metodika-vypoctu.md`.
- Srovnání investorů/variant: více běhů, v chatu tabulka se stejnými metrikami a stejným horizontem.

## Soubory skillu

- `scripts/engine.py` – výpočetní jádro (krok A `karta`, krok B `analyza`), scénáře, citlivost, mezní hodnoty, verdikt.
- `scripts/report.py` – zpracovaná analýza HTML/PDF s grafy.
- `scripts/export_xlsx.py` – XLSX se vzorci (měsíční model, roky, přehled), scénáře a daně jako hodnoty.
- `scripts/test_kontrolni.py` – kontrolní příklad a testy konzistence; spusť po jakékoli změně skriptů.
- `references/karta-a-profil.md` – všechna pole karty a profilu, co kam patří, výchozí hodnoty.
- `references/naklady-katalog.md` – co všechno do investice spadá a pravidla proti dvojímu započtení.
- `references/ceska-pravidla.md` – česká úvěrová a daňová pravidla se zdroji a datem ověření.
- `references/metodika-vypoctu.md` – definice toků a ukazatelů, zjednodušení modelu, parametry scénářů.
- `assets/priklad-karta.json`, `assets/priklad-profil.json` – vzorové soubory (smyšlená data).
- `assets/sablona-karty.md`, `assets/sablona-profilu.md` – formuláře k vyplnění pro uživatele.
