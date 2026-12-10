# Airealitniakademie Makléř

Plugin pro Claude, který provází českého realitního makléře běžnou prací při prodeji
a pronájmu: průzkum trhu, ocenění, náborová nabídka, inzerát, marketing a termíny obchodu.
Česky, podle českých pravidel a portálů.

Stav: **vlna 0** (základy). Hotová je dovednost `pruzkum-trhu` a sdílené podklady,
ze kterých čtou všechny další dovednosti.

## Obsah

```
.claude-plugin/plugin.json      # manifest pluginu (airealitniakademie-makler)
.claude-plugin/marketplace.json # katalog, ze kterého se plugin instaluje
references/
  styl.md                       # jak dovednosti píšou: jazyk, formáty, štítky původu
  slovnik.md                    # číselníky a pojmy: dispozice, plochy, PENB, vlastnictví
  slozka.md                     # složka nemovitosti: co kde leží, kdo co čte a zapisuje
skills/
  pruzkum-trhu/                 # srovnatelné nabídky a nájmy jako důkazy
    SKILL.md
    references/postup.md        # jak hledat a dokládat
    references/format.md        # tvar souboru pruzkum-trhu.json
    scripts/souhrn.py           # mediány, rozpětí, duplicity
    scripts/test_souhrn.py
    assets/priklad.json         # smyšlený vzor
```

## Instalace

V Claude Code (repozitář je zatím soukromý, je potřeba k němu mít přístup):

```
/plugin install airealitniakademie-makler --marketplace macmorn/airealitniakademie-makler
```

Pro vývoj z místního adresáře:

```bash
claude --plugin-dir .            # načte plugin z tohoto adresáře
```

## Testy

```bash
python3 -m unittest discover -s skills/pruzkum-trhu/scripts
```

Skripty potřebují jen Python 3.10+ bez dalších knihoven.

## Další vlny

1. `pravidla.md`, převod dovedností `ocenit-nemovitost`, `nabidka-pro-prodavajici`,
   `analyzovat-investici-do-nemovitosti`, nové `napsat-inzerat` a `zacit`.
2. `marketingove-materialy`, `web-nemovitosti`, `hlidat-terminy`.
3. `odpovedi-zajemcum` po zkušenostech pilotních makléřů.

Úpravy fotek a videa řeší samostatný plugin VisuGenie; tento plugin na něm nezávisí.

## Zdroje a licence

Texty jsou vlastní. Veřejné české zdroje (zákony, Sreality, ČÚZK, ČSÚ, MMR) parafrázujeme
a odkazujeme; nepřebíráme jejich texty ani značky. Kód a texty pluginu jsou proprietární.
