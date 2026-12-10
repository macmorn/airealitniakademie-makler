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
├── asistentka.md              # nastavení asistentky
├── .asistentka/               # pracovní soubory asistentky
├── Novák – Vinohradská 12/
└── Dvořák – Slezská 5/
```

Složky zakládá Claude, makléř nic ručně nevytváří. Rejstřík a složky spravuje skript
`skills/zacit/scripts/nemovitosti.py` v adresáři pluginu (`seznam`, `najit`, `zalozit`, `uzavrit`,
vždy s `--koren <cesta ke kořeni>`); při každém
běhu doplní do rejstříku i složky, které někdo založil ručně.

**Kde kořen hledat**, v tomto pořadí:

1. Cesta uložená v paměti (viz níže), pokud ji prostředí má.
2. `Nemovitosti/` v aktuální pracovní složce, nebo aktuální složka sama, když v ní leží
   `nemovitosti.json`.
3. Nic nenalezeno: v prostředí se soubory založ `Nemovitosti/` v aktuální pracovní složce
   a řekni makléři, kde je. Neptej se na to předem.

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

Rejstřík na disku je jediný zdroj pravdy. Paměť jen zkracuje cestu k němu:

- **Claude Code:** po prvním založení kořene nabídni zápis jednoho řádku do paměti projektu
  (`CLAUDE.md` nebo paměť Claude), např. „Nemovitosti makléře: ~/Reality/Nemovitosti“.
- **Aplikace Claude a Cowork s pamětí:** ulož si cestu ke kořeni a jméno makléře.
- **Bez paměti:** hledej kořen podle bodu 2 výše.

Do paměti nikdy neukládej osobní údaje klientů ani seznam nemovitostí; ten je v rejstříku.

## Prostředí bez souborů

V běžné konverzaci (Claude v prohlížeči nebo aplikaci bez přístupu ke složkám) složky
nejsou. Dovednost pak pracuje s přílohami a projektem konverzace a výsledek nabídne
ke stažení se stejným názvem souboru. Doporuč makléři jeden projekt Claude na nemovitost,
pojmenovaný jako složka („Novák – Vinohradská 12“).

## Profil makléře

V pracovním kořeni leží `makler.md`: jméno, firma, IČ, obvyklá provize a značka do
dokumentů. Zakládá ho dovednost `zacit` nebo první dovednost, která ho potřebuje;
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
├── marketing/                 # leták, exposé, příspěvky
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
| `marketingove-materialy` | `inzerat.md`, fotky | `marketing/` | vlna 2 |
| `hlidat-terminy` | `doklady/` (smlouvy) | `terminy.md` | vlna 2 |
| `asistentka` | `nemovitost.md`, `inzerat.md` | `stav.md`, `katastr.md`, `okoli.md`, `doklady/`, `fotky/` | vlna 2 |

## Pravidla

1. **Nejdřív vybrat, pak číst.** Dovednost nejdřív určí nemovitost (viz výše). Než se zeptá, projde `nemovitost.md`, své dřívější výstupy
   a doklady. Co najde, převezme a jedním krátkým blokem napíše, co a odkud převzala.
2. **Nepřepisovat cizí práci.** Dovednost mění jen své soubory. Do `nemovitost.md` smí
   doplnit chybějící řádek se štítkem původu; existující údaj nemění, při rozporu ukáže
   obě hodnoty a nechá makléře vybrat.
3. **Novější verze vedle starší.** Když už výstup existuje, dovednost se zeptá, zda ho
   aktualizovat. Starší verzi přejmenuje s datem (`pruzkum-trhu-2026-11-02.json`), nemaže.
4. **Osobní údaje jen tam, kde jsou potřeba.** Rodná čísla, telefony a doklady totožnosti
   do karet nepatří. Nic ze složky se neposílá třetím stranám bez svolení.
5. **Datum je v souboru, ne v hlavě.** Každý výstup nese datum, ke kterému platí.
