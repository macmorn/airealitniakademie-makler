# Airealitniakademie Makléř

Plugin pro Claude, který provází českého realitního makléře běžnou prací při prodeji
a pronájmu. Česky, podle českých pravidel a portálů.

Stav: **první verze (vlna 1)**. Začněte dovedností `zacit`.

| Dovednost | K čemu |
|---|---|
| `zacit` | úvodní menu, rozpracované nemovitosti, výběr nebo založení nemovitosti, profil makléře |
| `pruzkum-trhu` | srovnatelné nabídky a nájmy jako doložené důkazy |
| `ocenit-nemovitost` | orientační cenová analýza; jediná oceňovací metodika pluginu |
| `nabidka-pro-prodavajici` | náborová nabídka pro vlastníka: podklad → PDF |
| `analyzovat-investici-do-nemovitosti` | investiční analýza: peněžní tok, hypotéka, daně, PDF a XLSX |
| `napsat-inzerat` | pole a popis pro portály s kontrolou povinných údajů |
| `marketingove-materialy` | přes službu VisuGenie: výběr a pořadí fotek do inzerátu, úpravy fotek, video prohlídka, příspěvky na sociální sítě, vizualizovaný půdorys a web nemovitosti; vždy začíná fotkami |
| `pudorys` | půdorys přes VisuGenie z náčrtu, skenu nebo výkresu: čistý výkres, plochy místností, snímek 2D / 3D |
| `asistentka` | několikrát denně projde poštu (Gmail / Outlook), připraví koncepty odpovědí, naplánuje prohlídky podle kalendáře a dojezdů, vede přehled zakázek a klientů v artefaktu a hlídá, co zapadlo. Spusťte „nastav asistentku“. |

## Jak to drží pohromadě

- **Práce začíná nemovitostí** (`references/slozka.md`): všechny nemovitosti leží v `Nemovitosti/`
  s rejstříkem `nemovitosti.json`. Každá dovednost nejdřív určí nemovitost (najde ji, nechá vybrat
  ze seznamu, nebo založí složku z adresy), pak ji přečte, ptá se jen na to, co chybí, a výsledek
  do ní uloží. Složky zakládá Claude. Průzkum trhu tak teče do ocenění, nabídky i investice.
- **Sdílené podklady** v `references/`: `styl.md` (jazyk, formáty, štítky původu), `slovnik.md`
  (číselníky, plochy, PENB), `slozka.md` (složka nemovitosti), `pravidla.md` (svolení, inzerce,
  zákon 39/2020, diskriminace, AML, osobní údaje, jak mluvíme o právu; datum ověření).
- **Počítají skripty**, ne model: `souhrn.py` (průzkum), `vypocet.py` (metody ocenění),
  `kontrola.py` (čísla náborové nabídky), `engine.py` (investice), `kontrola_inzeratu.py` (inzerát).

## Instalace

Podrobný návod k instalaci, práci a testování je v [NAVOD.md](NAVOD.md) (anglicky [GUIDE.md](GUIDE.md)).
V aplikaci Claude: **Customize → Plugins → Add → Add marketplace → Add from a repository**,
zadat `macmorn/airealitniakademie-makler` a u pluginu kliknout na **Add** (zapnuté spouštění kódu,
připojený konektor Google Drive).

V Claude Code:

```
/plugin marketplace add macmorn/airealitniakademie-makler
/plugin install airealitniakademie-makler@airealitniakademie
```

Pro vývoj z místního adresáře:

```bash
claude --plugin-dir .
```

## Testy

```bash
for s in zacit pruzkum-trhu ocenit-nemovitost nabidka-pro-prodavajici napsat-inzerat asistentka marketingove-materialy; do
  python3 -m unittest discover -s "skills/$s/scripts"
done
python3 skills/analyzovat-investici-do-nemovitosti/scripts/test_kontrolni.py
```

Skripty běží na Windows, macOS i Linuxu a nepotřebují bash. Rejstřík, průzkum, ocenění a inzerát
potřebují jen Python 3.10+; první nastavení (`zacit`, `scripts/priprava.py`) doinstaluje zbytek. Investiční analýza potřebuje
`openpyxl` (XLSX) a `matplotlib` (grafy). PDF dělá `skills/zacit/scripts/pdf.py` tím, co je po ruce: Playwright,
Chrome v systému nebo WeasyPrint. Skripty běží i v cloudovém kontejneru aplikace Claude.

## Další vlny

1. `hlidat-terminy` (termíny obchodu z českých smluv), pak převzetí zakázky.
2. Seznam a WhatsApp pro asistentku; rozhodnutí, kde poběží přehled zakázek (CRM).

Marketingové materiály potřebují připojený konektor VisuGenie a předplatné VisuGenie;
dovednost makléře připojením provede. Letáky a exposé přijdou později. Plán a pořadí práce: [ROADMAP.md](ROADMAP.md).

## Zdroje a licence

Texty jsou vlastní. Veřejné české zdroje (zákony, Sreality, ČÚZK, ČSÚ, MMR) parafrázujeme
a odkazujeme; nepřebíráme jejich texty ani značky. Kód a texty pluginu jsou proprietární.
