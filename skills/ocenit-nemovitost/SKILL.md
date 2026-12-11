---
name: ocenit-nemovitost
description: Orientační cenová analýza české nemovitosti (byt, dům, pozemek, investiční nemovitost) – na „kolik to stojí?“, odhad prodejní ceny, cenové rozpětí, porovnání stavu, cenovou strategii. Vychází z průzkumu trhu (pruzkum-trhu), fotek a dokladů, vyhodnotí srovnávací, výnosovou, DCF, nákladovou a reziduální metodu a oddělí hodnotu od doporučené nabídkové ceny. Vlastní jedinou oceňovací metodiku pluginu; náborová nabídka a investiční analýza ji spouštějí uvnitř. Nejde o znalecký posudek.
---

# Ocenění nemovitosti

Připravíš doložitelnou **orientační cenovou analýzu** k danému datu. Tahle dovednost vlastní
jedinou oceňovací metodiku pluginu: když hodnotu potřebuje náborová nabídka nebo investiční
analýza, spustí tenhle postup a makléř se na nic neptá podruhé.

Než začneš, přečti [pravidla](../../references/pravidla.md), [styl](../../references/styl.md),
[slovník](../../references/slovnik.md) a [složku nemovitosti](../../references/slozka.md).

**Nejdřív urči nemovitost** podle kroku [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech):
najdi ji, nech makléře vybrat ze seznamu, nebo ji založ z adresy skriptem
`../zacit/scripts/nemovitosti.py`. Na Google Disku pracuj v [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie).
Teprve pak čti a ptej se. **Každý výstup hned ulož** podle [Uložení](../../references/slozka.md#uložení)
(`zaznamenat … --vystup oceneni`).

## 1. Nejdřív čti, pak se ptej

Projdi zprávu, přílohy a složku nemovitosti: `nemovitost.md`, doklady, fotky,
`pruzkum-trhu.json`, starší `oceneni.md`. Jedním blokem napiš, co jsi převzal a odkud.

Pak se zeptej jen na to, co chybí a mění výsledek (nejvýš pět skupin najednou):

1. Účel a datum: prodej, koupě, investice; stav nyní, nebo po úpravách.
2. Typ (podle kolaudace/katastru), lokalita, vlastnictví.
3. Dispozice a plocha **s typem**; příslušenství zvlášť.
4. Stav, rok a rozsah rekonstrukce; co z vybavení zůstává.
5. Aktuální fotky (kuchyň, koupelna, pokoje, dům), případně půdorys a odkaz na inzerát.

Postup rozhovoru a posouzení fotek je v [vstup-a-fotky.md](references/vstup-a-fotky.md).
Bez typu, lokality a plochy s typem cenu nepřiděluj. Chybějící fotky si vyžádej; když nejsou,
pokračuj s označeným neověřeným stavem. Přání vlastníka ohledně ceny zapiš zvlášť a nenech
se jím vést.

## 2. Ověř stav z fotek

Prohlédni skutečné fotky nástrojem pro vidění a zapiš, které jsi viděl. Odděl technický stav,
standard povrchů a stav domu. Vizualizace a virtuální staging nejsou důkaz současného stavu.
Z fotek nedovozuj skryté rozvody, statiku ani právní stav.

## 3. Vezmi důkazy z průzkumu trhu

Srovnání nehledáš sám. Když `pruzkum-trhu.json` chybí nebo je starší než 60 dní, proveď
nejdřív postup dovednosti `pruzkum-trhu` (stejný profil subjektu, žádné nové otázky)
a pak pokračuj. Z jeho souhrnu převezmi rozpětí a upozornění.

Nabídkové a doložené prodejní ceny neslévej. Rezervace ani stažený inzerát prodej nedokládá.
Neodečítej paušální slevu z nabídek.

## 4. Spočítej metody

Přečti [metody](references/metody.md). Postup:

1. Kostra srovnávací metody z průzkumu:
   ```bash
   python3 <cesta ke skillu>/scripts/vypocet.py --kostra "<složka>/pruzkum-trhu.json" --output vstup.json
   ```
2. Doplň korekce (stav, podlaží, příslušenství, poloha …) v Kč, každou se zdůvodněním
   a důkazem, a uprav výchozí korekci plochy, pokud ji místní data nepodporují.
3. Přidej další metody, na které jsou podklady (výnosová, DCF, nákladová, reziduální).
4. Spočítej: `python3 <cesta ke skillu>/scripts/vypocet.py vstup.json --output vypocet.json`.

U každé metody uveď stav: **spočteno**, **podmíněný scénář**, **chybí podklady**, nebo
**pro tento případ nevhodné**, s důvodem. Nic nepočítej z hlavy a nedoplňuj chybějící
sazby, náklady ani prodeje z paměti.

## 5. Hodnota a nabídková strategie

Výsledek má dvě oddělené části:

- **Hodnota:** rozpětí a bodový odhad, cenová báze (z nabídek / z doložených prodejů /
  podmíněná), míra jistoty. Bodový odhad není průměr metod; jednou větou zdůvodni,
  kam ho posazuješ.
- **Nabídková strategie:** doporučená nabídková cena s prostorem pro vyjednávání
  a případně varianty vedlejších jednotek a balíčku podle [metod](references/metody.md#od-hodnoty-k-nabídkové-ceně).

Zaokrouhli podle nejistoty. Neslibuj dobu prodeje.

## 6. Ulož a předej

Strukturu výstupu najdeš v [vystup.md](references/vystup.md). Do složky ulož `oceneni.md`.
Na jeho začátek dej vždy tento blok, aby ho další dovednosti přečetly bez ptaní:

```markdown
## Výsledek
- Datum: 10. 12. 2026
- Hodnota: 7,10–7,45 mil. Kč, bodový odhad 7 280 000 Kč
- Báze: z nabídek (5 srovnání), jistota střední
- Doporučená nabídková cena: 7 490 000 Kč (+2,9 %)
- Vedlejší jednotky: sklep 150 000–180 000 Kč (samostatně)
- Hlavní nejistoty: stav domu neověřen, chybí PENB
```

V konverzaci napiš výsledek jednou větou, tabulku srovnání s korekcemi, stav všech metod,
co by odhad zpřesnilo a jednou větu: „Jde o orientační cenovou analýzu, nikoli znalecký
nebo bankovní posudek.“ Nabídni další kroky: náborovou nabídku pro vlastníka
(`nabidka-pro-prodavajici`), inzerát (`napsat-inzerat`), nebo investiční analýzu.

## Když tě spouští jiná dovednost

Náborová nabídka a investiční analýza tě spouštějí uvnitř svého postupu. Pak se neptej
na nic, co už ta dovednost zjistila, nevypisuj celou analýzu do konverzace a jen ulož
`oceneni.md` a vrať blok Výsledek. Na nejasnost, která mění hodnotu, se zeptej jednou.
