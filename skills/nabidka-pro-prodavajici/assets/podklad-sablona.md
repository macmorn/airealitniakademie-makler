# PODKLAD K TRŽNÍMU OCENĚNÍ
**{{Adresa}}** · zpracováno {{datum}} · verze 1

> Tenhle soubor je ke čtení a přepisování. Přepiš cokoli přímo v textu, škrtej,
> dopisuj poznámky. Až bude sedět, řekni a vygeneruje se z toho PDF prezentace.
> Značky **⚠ K OVĚŘENÍ** ukazují místa, kde jsem si nebyl jistý – ta projdi nejdřív.

---

## 0 · Co jsem měl k dispozici

| Podklad | Máme | Poznámka |
|---|---|---|
| List vlastnictví | {{ano / ne}} | {{...}} |
| Výpisy vedlejších jednotek | {{ano / ne}} | {{...}} |
| Průzkum trhu (`pruzkum-trhu.json`) | {{ano, ze dne … / ne}} | {{počet srovnání}} |
| Ocenění (`oceneni.md`) | {{ano, ze dne …}} | {{...}} |
| Cenový report od makléře | {{ano / ne}} | {{...}} |
| Půdorys, prohlášení vlastníka | {{ano / ne}} | {{...}} |
| Fotografie | {{počet}} | {{...}} |
| Přepis schůzky / zápis | {{ano / ne}} | {{...}} |

**Chybí a ovlivňuje to výsledek:** {{seznam, nebo „nic zásadního"}}

---

## 1 · Předmět ocenění

- Jednotka: {{...}}
- Dispozice a plocha: {{...}}
- Vedlejší plochy: {{...}}  ⚠ K OVĚŘENÍ {{odkud údaj pochází}}
- Umístění: {{patro / celkem, orientace}}
- Stav: {{...}}
- Vlastník: {{...}}
- Vlastnictví: {{osobní / družstevní}}

---

## 2 · Cena

### Jak jsem se k číslu dostal

*(Převzato z `oceneni.md`; při změně ceny se ocenění přepočítá tam, ne tady.)*

**Zdroj 1 – {{název}}:** {{částka}} ({{Kč/m²}}, {{počet}} srovnání, {{datum}})
{{co zachycuje a co ne}}

**Zdroj 2 – {{název}}:** {{rozpětí}}
{{jaké korekce, proti kterým nabídkám}}

**Kontrolní přepočet:** {{vážená plocha nebo jiný přepočet}}

**Bodový odhad: {{částka}}** – {{proč právě tady, ne uprostřed mezi zdroji}}

### Doporučené ceny

| Položka | Tržní rozpětí | Střed odhadu | Nabídková cena |
|---|---|---|---|
| {{hlavní jednotka}} | {{...}} | {{...}} | **{{...}}** |
| {{vedlejší}} | {{...}} | {{...}} | **{{...}}** |

- Součet středů: {{...}}
- Rozpětí celku: {{...}}
- Doporučená cena balíčku: **{{...}}** (sleva {{X}} % proti součtu {{...}})

⚠ Pozn.: když v tabulce přepíšeš jakoukoli cenu, součty i provize se musí přepočítat.
Řekni mi to a přepočítám.

---

## 3 · Varianty rozsahu prodeje

**A – {{název}}:** {{cena}}. {{co zůstává vlastníkovi, komu to vyhovuje}}

**B – {{název}}:** {{cena}}. {{...}}

**C – {{název}}:** {{cena}}. {{...}}

**Doporučuji:** {{která varianta a proč}}

---

## 4 · Prodejní argumenty

{{3–5 odrážek – to, co skutečně odlišuje tuhle nemovitost od konkurence v okolí}}

**Slabiny, se kterými je třeba počítat:** {{...}}
*(Do PDF nejdou, ale makléř je má znát dřív než kupující.)*

---

## 5 · Návaznost obchodů

{{Vynech celou sekci, pokud prodej na nic nenavazuje.}}

Řetězec: {{1 · prodej}} → {{2 · koupě}} → {{3 · návazná koupě}}

| Termín | Milník | Co se děje | Na čem to visí |
|---|---|---|---|
| {{...}} | {{...}} | {{...}} | {{...}} |

**Kritický bod:** {{krok, jehož zpoždění posune všechno ostatní}}
**Záložní varianty:** {{...}}

---

## 6 · Prodejní postup

| # | Krok | Obsah | Termín |
|---|---|---|---|
| 1 | {{...}} | {{...}} | {{...}} |

**První cenová revize:** {{po kolika dnech a podle jakého signálu}}
**Cílové datum kupujícího:** {{...}}

---

## 7 · Služby a odměna

- Zprostředkovatel: {{jméno / firma}}, IČ {{8 číslic}}
- Nabídková cena, ze které se počítá: {{...}}
- Sazba: {{X}} % + DPH = {{Y}} % z kupní ceny
- Modelová provize: {{...}} vč. DPH
- Rozsah služby je postavený pro: {{který rozsah prodeje}}

**V odměně je zahrnuto:** {{bloky – marketing, prodejní proces, právní servis, návazná koupě}}

---

## 8 · Právní stav a limity

| Položka | Údaj | Zdroj |
|---|---|---|
| Jednotka | {{...}} | LV {{...}} |
| Zástavní věřitel | {{...}} | LV |
| Omezení dispozice | {{...}} | LV |

**Nutno ověřit před podpisem:** {{...}}

**Limity ocenění:** {{co chybělo, které hodnoty jsou pracovní}}

**Použité podklady:** {{seznam s daty}}

---

## 9 · Otázky na vlastníka

{{Věci, které dokument potřebuje, ale nikdo je zatím neřekl. Když je seznam prázdný, napiš „žádné".}}

---

## 10 · Kontrola výpočtů

```
{{sem vlož výstup scripts/kontrola.py}}
```
