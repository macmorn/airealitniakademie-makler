# Složka nemovitosti

Jeden případ = jedna složka. Každá dovednost ji přečte **dřív, než se na cokoli zeptá**,
převezme, co v ní je, a svůj výsledek do ní uloží zpět. Díky tomu makléř nic nezadává
dvakrát a všechny dovednosti pracují se stejnými čísly.

## Pracovní kořen a rejstřík

Všechny nemovitosti makléře leží v jedné složce **`Nemovitosti/`** (pracovní kořen):

```
Nemovitosti/
├── nemovitosti.json           # rejstřík: zdroj pravdy o tom, jaké nemovitosti existují
├── makler.md                  # profil makléře
├── zpetna-vazba.md            # přání a chyby pro tým, když konektor nemá send_feedback
├── asistentka.md              # nastavení asistentky
├── .asistentka/               # pracovní soubory asistentky
├── Novák – Vinohradská 12/
└── Dvořák – Slezská 5/
```

Složky zakládá Claude, makléř nic ručně nevytváří. Rejstřík a složky spravuje skript
`skills/zacit/scripts/nemovitosti.py` v adresáři pluginu (`seznam`, `najit`, `zalozit`, `uzavrit`,
`zaznamenat`, vždy s `--koren <cesta ke kořeni>`); při každém běhu doplní do rejstříku i složky,
které někdo založil ručně.

**Kde kořen je**, v tomto pořadí:

1. **Google Disk (výchozí; v aplikaci Claude povinný):** složka `Nemovitosti` na Disku makléře,
   přes konektor Google Drive. Najdi ji vyhledáním složky toho jména; víc složek toho jména →
   zeptej se, kterou. Když není, založ ji v kořeni Disku a řekni makléři, kde je. Pracuj s ní
   přes [pracovní kopii](#google-disk-pracovní-kopie).
2. **Místní složka**, jen když konektor Google Drive v konverzaci není a prostředí má složky
   (vývoj v Claude Code): `Nemovitosti/` v aktuální pracovní složce, nebo aktuální složka sama,
   když v ní leží `nemovitosti.json`; jinak ji tam založ. Na místní složku se pracovní kopie
   nepoužívá, skripty běží přímo nad ní.
3. **Ani jedno:** viz [Bez Disku a bez složek](#bez-disku-a-bez-složek). Když konektor chybí
   v aplikaci Claude, řekni jednou: „Připojte prosím Google Drive (Nastavení → Connectors), ať
   se vaše nemovitosti ukládají a máte je i v telefonu.“

## Google Disk: pracovní kopie

Skripty pracují se soubory na disku prostředí, kde Claude spouští kód. Soubory z Disku proto
dovednost stáhne do **pracovní kopie** `/tmp/Nemovitosti/` se stejným uspořádáním, pracuje v ní
a na konci uloží zpět jen to, co se změnilo. V příkazech je pak `<kořen>` = `/tmp/Nemovitosti`.

1. **Kořen kopie.** Stáhni `nemovitosti.json`, `makler.md` a `.priprava.json` (když jsou). Pro každou podsložku
   `Nemovitosti` na Disku založ v kopii **prázdnou** složku stejného jména, ať rejstřík vidí
   všechny nemovitosti. Když kopie z dřívějška v konverzaci existuje, stáhni rejstřík znovu.
2. **Složka nemovitosti.** Až je jasné, o kterou jde, stáhni z její složky textové soubory
   (`.md`, `.json`, `.csv`), které dovednost čte, i ze podsložek, beze změny obsahu. Fotky
   a PDF si prohlížej přímo přes konektor; do kopie je stáhni, jen když je potřebuje skript
   (fotka do PDF). Když to nejde, řekni to a pokračuj bez nich.
3. **Zapamatuj stav** hned po stažení:
   `python3 <cesta ke skillu>/../zacit/scripts/kopie.py --koren /tmp/Nemovitosti zapamatovat`.
4. **Pracuj** v kopii: skripty s `--koren /tmp/Nemovitosti`, výstupy do složky nemovitosti v kopii.
5. **Ulož zpět** podle [Uložení](#uložení).

Co na Disk vložil makléř sám (fotky, skeny, dokumenty), Claude jen čte: konektor smí měnit jen
soubory, které Claude vytvořil. Takové soubory nepřesouvej, nepřejmenovávej ani nemaž
a odkazuj na ně tam, kde jsou.

## Uložení

Každá dovednost končí uložením, i když ji makléř přeruší po prvním výstupu.

1. **Na Disku:** spusť `<cesta ke skillu>/../zacit/scripts/kopie.py --koren /tmp/Nemovitosti zmeny`. Každý soubor z `nove` vytvoř
   na Disku ve stejné cestě (chybějící podsložky založ); každý ze `zmenene` na Disku nahraď
   novým obsahem. `smazane` jen ohlas, na Disku nic nemaž.
2. **Rejstřík naposled:** když se mění `nemovitosti.json`, stáhni těsně před uložením jeho
   aktuální verzi z Disku. Když se od stažení změnila, zopakuj svou změnu (`zalozit`, `uzavrit`,
   `zaznamenat`) nad aktuální verzí a ulož tu. Nikdy nepřepisuj rejstřík starší kopií.
3. **Zaznamenej práci:** `<cesta ke skillu>/../zacit/scripts/nemovitosti.py --koren "<kořen>" zaznamenat "<složka>" [--vystup <výstup>]`
   (`pruzkum-trhu`, `oceneni`, `nabidka`, `investice`, `inzerat`, `marketing`), ať přehled ukáže, co je hotové.
   Na Disku to udělej před krokem 2.
4. Jednou větou řekni, co se uložilo a kam („Uloženo na Google Disk: Nemovitosti/Novák –
   Vinohradská 12/oceneni.md“). Když uložení selže, řekni to a nabídni soubor ke stažení.

## Která nemovitost (stejně ve všech dovednostech)

Každá dovednost začíná tímto krokem, dřív než cokoli čte nebo se ptá:

1. **Je to jasné z kontextu?** Makléř nemovitost jmenoval („Vinohradská“, „Novák“), nebo se
   v konverzaci už na jedné pracuje. Ověř ji `najit`; jedna shoda = pokračuj a jednou větou
   řekni, se kterou složkou pracuješ.
2. **Není to jasné:** spusť `seznam` a ukaž rozpracované nemovitosti (nejnovější nahoře,
   co je hotové). Zeptej se jednou: „Na které nemovitosti pracujeme? Číslo ze seznamu,
   nebo adresa nové.“
3. **Nová nemovitost:** stačí adresa, příjmení klienta a druh (prodej / pronájem / koupě /
   investice). Založ ji `zalozit` hned, bez dalšího potvrzování, a pokračuj v práci.
   Když makléř příjmení neřekne, založ složku jen s adresou.
4. **Víc shod:** ukaž je a nech vybrat. Nikdy nehádej mezi dvěma nemovitostmi.

Uzavřenou zakázku (prodáno, staženo) označ `uzavrit`, až to makléř řekne; složka zůstává.

## Paměť

Rejstřík je jediný zdroj pravdy. Paměť jen zkracuje cestu k němu:

- **Aplikace Claude s pamětí:** ulož si, že nemovitosti jsou na Google Disku ve složce
  `Nemovitosti`, a jméno makléře.
- **Claude Code (vývoj):** po prvním založení místního kořene nabídni zápis jednoho řádku do
  paměti projektu, např. „Nemovitosti makléře: ~/Reality/Nemovitosti“.

Do paměti nikdy neukládej osobní údaje klientů ani seznam nemovitostí; ten je v rejstříku.

## Bez Disku a bez složek

Bez konektoru Google Drive a bez místní složky dovednost pracuje s přílohami konverzace
a výsledek nabídne ke stažení se stejným názvem souboru, jaký by měl ve složce.

## Profil makléře

V pracovním kořeni leží `makler.md`: jméno, firma, IČ, obvyklá provize, značka do
dokumentů a **Tón** textů (z jeho starších inzerátů, zapisuje `napsat-inzerat`). Zakládá ho dovednost `zacit` nebo první dovednost, která ho potřebuje;
ostatní ho čtou a na tyto údaje se znovu neptají.

## Název složky

`Příjmení – Ulice číslo/`, například `Novák – Vinohradská 12/`.
U pozemku bez adresy `Příjmení – katastrální území parcela/`.
Příjmení je klientovo (vlastník nebo kupující), aby makléř složku našel; do marketingových
výstupů se nikdy nepřenáší.

## Uspořádání

```
Novák – Vinohradská 12/
├── nemovitost.md              # stručná karta případu (viz níže)
├── doklady/                   # LV, nabývací titul, PENB, potvrzení SVJ, smlouvy …
├── fotky/                     # originální fotky; upravené verze ve fotky/upravene/
├── pruzkum-trhu.json          # důkazy z průzkumu trhu (pruzkum-trhu)
├── pruzkum-trhu.md            # krátký souhrn průzkumu pro čtení
├── oceneni.md                 # orientační cenová analýza (ocenit-nemovitost, vlna 1)
├── nabidka/                   # podklad a PDF náborové nabídky (nabidka-pro-prodavajici)
├── investice/                 # karta a analýzy pro investory
├── inzerat.json               # pole a popis pro kontrolu (napsat-inzerat)
├── inzerat.md                 # pole pro portály + popis (napsat-inzerat)
├── marketing/                 # plán, výběr fotek, video, příspěvky, web (marketingove-materialy)
├── stav.md                    # stav zakázky (asistentka, přepisuje se)
├── katastr.md                 # veřejné údaje z katastru (asistentka)
├── okoli.md                   # veřejné údaje o okolí a územním plánu (asistentka)
└── terminy.md                 # termíny obchodu (hlidat-terminy)
```

Dovednost vytváří jen to, co sama potřebuje. Prázdné podsložky předem nezakládá.

## nemovitost.md

Krátká karta, kterou čtou všechny dovednosti. Píše se do ní jen to, co je doložené nebo
co makléř řekl, vždy se štítkem původu ze [stylu](styl.md#původ-každého-údaje).

```markdown
# Vinohradská 12, Praha 2 – byt 2+kk

- Druh: prodej
- Typ: byt, 2+kk, osobní vlastnictví            (doklad: LV ze 3. 12. 2026)
- Plocha: 54,20 m² užitná; balkon 4,10 m²        (uvedl uživatel)
- Podlaží: 3. patro (4. NP), výtah ano           (viděno: fotka 7)
- Stav: udržovaný, kuchyň 2018                   (uvedl uživatel)
- PENB: C                                        (doklad: PENB z 5. 2. 2024)
- Lokalita pro průzkum: Praha 2 – Vinohrady, ulice
- Klient: Jan Novák, prodávající
- Poznámky: …
```

Toto je zatím jen lidsky čitelná karta. Jednotný strojový záznam o nemovitosti pro všechny
dovednosti přijde později a bude bydlet ve stejné složce.

## Kdo co čte a zapisuje

| Dovednost | Čte | Zapisuje | Stav |
|---|---|---|---|
| `pruzkum-trhu` | `nemovitost.md`, fotky, starší `pruzkum-trhu.json` | `pruzkum-trhu.json`, `pruzkum-trhu.md` | vlna 0 |
| `zacit` | rejstřík, `makler.md` | rejstřík, `makler.md`, nová složka s `nemovitost.md` | vlna 1 |
| `ocenit-nemovitost` | `nemovitost.md`, `pruzkum-trhu.json`, fotky, doklady | `oceneni.md` | vlna 1 |
| `nabidka-pro-prodavajici` | vše výše, `oceneni.md`, `makler.md` | `nabidka/` | vlna 1 |
| `analyzovat-investici-do-nemovitosti` | `nemovitost.md`, `pruzkum-trhu.json` (nájmy), `oceneni.md` | `investice/` | vlna 1 |
| `napsat-inzerat` | `nemovitost.md`, doklady, `oceneni.md`, `makler.md` | `inzerat.json`, `inzerat.md` | vlna 1 |
| `marketingove-materialy` | `nemovitost.md`, `inzerat.json`, `oceneni.md`, `makler.md`, fotky | `fotky/upravene/`, `marketing/` (`plan.md`, `fotky.json`, `pudorys.md`, `video/`, `prispevky/`, `web.md`) | vlna 3 |
| `pudorys` | náčrt v `doklady/` nebo `fotky/` | `fotky/upravene/pudorys*.jpg`, `marketing/pudorys.md` | vlna 3 |
| `hlidat-terminy` | `doklady/` (smlouvy) | `terminy.md` | vlna 2 |
| `asistentka` | `nemovitost.md`, `inzerat.md` | `stav.md`, `katastr.md`, `okoli.md`, `doklady/`, `fotky/` | vlna 2 |

## Pravidla

1. **Nejdřív vybrat, pak číst.** Dovednost nejdřív určí nemovitost (viz výše). Než se zeptá, projde `nemovitost.md`, své dřívější výstupy
   a doklady. Co najde, převezme a jedním krátkým blokem napíše, co a odkud převzala.
2. **Nepřepisovat cizí práci.** Dovednost mění jen své soubory. Do `nemovitost.md` smí
   doplnit chybějící řádek se štítkem původu; existující údaj nemění, při rozporu ukáže
   obě hodnoty a nechá makléře vybrat.
3. **Novější verze vedle starší.** Když už výstup existuje, dovednost se zeptá, zda ho
   aktualizovat. Starší obsah uloží jako nový soubor s datem (`pruzkum-trhu-2026-11-02.json`)
   a teprve pak výstup přepíše; nic nepřejmenovává ani nemaže.
4. **Osobní údaje jen tam, kde jsou potřeba.** Rodná čísla, telefony a doklady totožnosti
   do karet nepatří. Nic ze složky se neposílá třetím stranám bez svolení.
5. **Datum je v souboru, ne v hlavě.** Každý výstup nese datum, ke kterému platí.
