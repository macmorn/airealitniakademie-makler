# Metody, korekce a přesné výpočty

Obsah: společná pravidla; srovnání; výnos; DCF; náklady; reziduum; syntéza; od hodnoty k nabídkové ceně;
vedlejší jednotky; kalkulátor.

Tohle je **jediná oceňovací metodika pluginu**. Používá ji `ocenit-nemovitost` a stejně tak
`nabidka-pro-prodavajici` a `analyzovat-investici-do-nemovitosti`, když potřebují hodnotu.

## Společná pravidla

Definovat účel, datum, stav „nyní/po realizaci“, vlastnický zájem a cenovou bázi.
Oddělit doložený údaj, vizuální pozorování, odborný předpoklad a hypotetický scénář.
Ke každému zásadnímu číslu připojit zdroj, datum, jednotku a nejistotu. Držet jednotný
režim DPH, ploch, časování a nákladů. Stejnou položku nezapočítat dvakrát.
Při chybějícím vstupu vyžádat/dohledat podklad nebo označit „chybí podklady“.
Známý vzorec sám o sobě neznamená dostupnou metodu. Libovolná čísla použít jen jako
výslovně hypotetický scénář. Procenta ve skriptu zapisovat desetinně: 5 % = 0.05.

## Srovnávací metoda

Preferovat nejpodobnější doložené prodeje; samostatně analyzovat nabídky.
Zapsat původní cenu a doložené normalizace poplatků, DPH a povinných příplatků.

`upravená cena = normalizovaná cena srovnání + součet jednotlivých korekcí v Kč`

Je-li srovnání v daném prvku lepší než subjekt, cenu srovnání snížit; je-li horší, zvýšit.
U každé korekce uvést vlastnost, rozdíl, směr, částku/rozpětí, důkaz, jistotu a překryvy.
Posoudit velikost, polohu, čas, stav bytu, stav domu, standard, příslušenství, vlastnictví
a vybavení. Překrývající se položky sloučit. Nulovou korekci použít pro doloženou shodu
či zanedbatelný vliv; neznámou vlastnost nezaměnit za nulu. Zásadní nejistotu bez opory
neprohlásit za spolehlivý bodový odhad; uvést scénář nebo omezený kvalitativní indikátor.

Korekce odvodit přednostně z více místních párových prodejů či vhodného modelu.
U páru oddělit ostatní rozdíly; rozdíl ceny novostavby a starého bytu nepřičíst celý balkonu.
Modelové koeficienty musí odpovídat segmentu a datu. Při slabých důkazech připustit
zdůvodněný odborný scénář s nízkou jistotou, nikoli univerzální sazebník.
Rozpočet rekonstrukce použít jako vodítko spolu s časem a rizikem; nezaručuje růst ceny 1:1.
Nábytek oddělit a zohlednit jen doložený vliv na cenu balíčku. Novou kuchyň nepřičíst
podruhé, pokud už ji zachytila korekce standardu.

Při koeficientech uvést směr a jednoznačný vzorec; výsledné změny převést na Kč.
Nesčítat procenta a nenásobit koeficienty bez vysvětlení. Kč/m² používat diagnosticky;
dodatečný metr neoceňovat automaticky průměrnou sazbou celého bytu. Zohlednit místní
vliv velikosti a stejnou definici ploch.

Pro upravené ceny uvést rozpětí, medián a zdůvodněné relativní váhy podle podobnosti,
ověření a aktuálnosti. Váhy nejsou pravděpodobnosti. Medián je pomůcka, ne automatický
závěr. Posoudit citlivost na nejisté korekce. Neslévat nabídkový a transakční vzorek;
nepoužívat paušální slevu z nabídky. Při pouze nabídkových datech uvést „orientační cenové
rozpětí odvozené z nabídek“; případné očekávání prodeje podmínit předpoklady.

## Výnosová metoda – přímá kapitalizace

Použít pro udržitelný nájemní výnos. Doložit sjednaný či tržní nájem bez průtokových služeb/energií.

`efektivní příjem = plánovaný roční nájem × (1 − neobsazenost/výpadky) + ostatní čisté příjmy`

`NOI = efektivní roční příjem − provozní náklady nesené vlastníkem`

`hodnota = stabilizované NOI / kapitalizační míra`

Rozložit provozní náklady na správu, pojištění, běžnou údržbu, příslušné daně z nemovitosti
a další náklady vlastníka. Splátky, úroky financování a osobní daň z příjmů nezahrnout
do unlevered NOI. Fond oprav/SVJ rozlišit podle ekonomické povahy a použité tržní báze;
nedvojit rezervu, financování a tutéž opravu/CAPEX. Velké jednorázové investice modelovat
explicitně či korekcí stavu mimo stabilizované NOI.
Cap rate doložit investičními transakcemi nebo relevantním zdrojem. Nájem/nabídková cena
je nabídkový hrubý výnos, ne automaticky čistá cap rate. Libovolných 5 % nevydávat za
místní parametr. Použít odůvodněné rozpětí a citlivost. Při nekladném NOI nepoužít
jednoduchou kladnou kapitalizační hodnotu.

## Výnosová metoda – DCF

Použít pro proměnlivé nájmy, obsazenost a investice. Nevydávat za nezávislý hlas vůči
kapitalizaci týchž příjmů. Každoročně vyčíslit `CF = příjmy po výpadcích − provoz − CAPEX`
před financováním a držet konzistentní daňovou bázi.

`V = součet CF_t / (1+r)^t + čistá konečná hodnota / (1+r)^n`

Konečnou hodnotu odvodit scénářem prodeje nebo `NOI_(n+1) / konečná cap rate`;
odečíst prodejní náklady. Použít NOI následujícího roku, ne CF po investicích.
Prodej nezapočítat současně do CF i konečné hodnoty. Diskont a cap rate rozlišit.
Držet konzistenci nominálních/reálných a před-/po-daňových toků a sazeb.
Ukázat významnou citlivost na nájem, obsazenost, diskont, CAPEX a konečnou hodnotu.
Bez dat nevytvořit dlouhodobou prognózu z paměti; uvést scénář či chybějící podklady.

## Nákladová metoda

`V = samostatná hodnota pozemku + dnešní náklady obdobné nové stavby − znehodnocení stavby`

Doložit pozemek srovnáním, stavbu místně a časově relevantním rozpočtem/benchmarkem,
rozsah vedlejších nákladů a znehodnocení fyzické, funkční i vnější. Pozemek neopotřebovávat.
Neodvozovat pozemek odečtem ze srovnávacího výsledku, který má metoda nezávisle kontrolovat.
Nesmíchat náklady za užitný m², zastavěný m² či obestavěný m³; převody doložit.
Náklad není automaticky tržní hodnota. U jednotky bez doložitelné alokace stavby/pozemku
a nákladů označit nevhodnost či chybějící data. Cenu celého domu nepřičíst jedinému bytu.
Technickou životnost z fotografie nevydávat za stavební průzkum.

## Reziduální metoda

Použít jen při reálně možném developmentu/přestavbě; ověřit využití, kapacity, povolení,
plochy a harmonogram. Přání vlastníka není důkaz stavebních práv.

`reziduum = hodnota dokončeného projektu − náklady realizace − financování − zisk developera`

Do realizace zahrnout stavbu, projekt, povolování, infrastrukturu, demolici, rezervy,
prodejní/právní a ostatní relevantní náklady. Hledanou cenu pozemku znovu neodečítat.
U zisku vysvětlit bázi (výnosy/náklady/absolutní částka); u financování výši, časování
a vztah k ceně pozemku. Sjednotit DPH. U víceletého projektu preferovat časový model
a odlišit dnešní hodnotu a statické reziduum. Stejné riziko nekumulovat bez vysvětlení.
Ukázat citlivost alespoň výnosů a nákladů. Záporné reziduum znamená neproveditelnost
za předpokladů, ne automaticky zápornou tržní cenu pozemku. Pro hotový byt bez projektu
uvést „pro tento případ nevhodné“.

## Závěrečná kombinace

Porovnávat stejný předmět, datum a cenovou bázi. Při rozporu prověřit vstupy a vysvětlit
jeho příčinu; nevyřešit ho prostým průměrem. Zdůvodnit hlavní metodu a podpůrné kontroly,
jejich kvalitu i závislost. Scénáře nedat na roveň ověřeným transakcím.
Strategii rychlého prodeje či ambiciózní nabídky podložit; nepřidat libovolné procento ani slib lhůty.

## Kontrolní přepočet vážené plochy

Volitelná kontrola, ne hlavní metoda a ne univerzální sazebník. Vážená plocha = vnitřní
plocha + venkovní plocha × koeficient; koeficient volí makléř podle kvality a využitelnosti
a v dokumentu ho uvede jako zvyklost. Obvyklá praxe: velký balkon či terasa 0,25–0,35,
malý balkon 0,15–0,25, lodžie 0,30–0,40, předzahrádka 0,10–0,20, sklep mimo byt 0,20–0,35.
Garážové stání oceňovat samostatně. Mimořádně velkou terasu koeficient podhodnotí;
řešit ji korekcí ve srovnávací metodě. Když kontrola vyjde jinak než srovnání, vysvětlit
proč, nepřiklánět se k ní automaticky.

## Od hodnoty k nabídkové ceně

Hodnota (rozpětí a bodový odhad) a nabídková strategie jsou **dvě různé věci** a ve výstupu
stojí zvlášť. Bodový odhad není průměr metod ani zdrojů: uvést oba hlavní pohledy, u každého
co zachycuje a co ne, a jednou větou, kam a proč je odhad posazen.

Nabídková cena = bodový odhad + prostor pro vyjednávání. Obvyklá praxe je +1 až +4 %;
malý prostor znamená rychlejší prodej, velký delší dobu na trhu a riziko, že nabídka „vyčichne“.
Nad +6 % musí být důvod napsaný (žádné srovnatelné nabídky, unikátní nemovitost, netlačí čas).
Zaokrouhlit na čitelné číslo (7 790 000 Kč, ne 7 786 400 Kč). Procenta jsou zvyklost,
ne tržní důkaz; strategii nevydávat za hodnotu.

## Vedlejší jednotky a balíček

Sklep, garážové stání a jiné právně samostatné jednotky ocenit samostatně, když si je
vlastník může nechat. Varianty: **A** jen hlavní jednotka, **B** s praktickým příslušenstvím,
**C** celý soubor mírně pod součtem samostatných nabídek. Sleva za balíček bývá symbolická,
0,3–2 %; větší nechává peníze na stole.

Plochu odvozenou z podílu na společných částech (např. 551/364173 → 5,51 m²) uvádět jako
**pracovní hodnotu, ne měření**, a zopakovat to v limitech ocenění.

## Použití kalkulátoru

Kostru srovnávací metody připravit z průzkumu trhu:
`python3 scripts/vypocet.py --kostra "<složka>/pruzkum-trhu.json" > vstup.json`.
Kostra převezme zařazené prodeje se stejným typem plochy a ke každému přidá jedinou výchozí
korekci rozdílu plochy (označenou jako odhad). Doplnit korekce stavu, podlaží, příslušenství
atd. podle důkazů a výchozí korekci plochy upravit, pokud ji místní data nepodporují.

Spustit `python3 scripts/vypocet.py vstup.json --output vypocet.json` z adresáře skillu;
bez vstupní cesty lze poslat JSON na stdin. Poslat jen metody s vyplněnými vstupy.
Skript ověřuje aritmetiku, ne tržní pravdivost, fotky nebo vhodnost předpokladů.
Všechny peníze zadat v Kč, sazby desetinně; náklady včetně nul vyplnit explicitně.
Původ/jistotu vstupů uvést i v reportu. Pro každou alternativu použít oddělený běh.

Syntetický formát; žádné z čísel není tržní výchozí hodnota:

```json
{
  "comparative": [
    {"id": "priklad-A", "price_basis": "asking", "price_czk": 6000000,
     "source": "syntetický příklad", "weight": 1,
     "adjustments": [
       {"label": "horší stav srovnání", "amount_czk": 400000,
        "reason": "převést na stav subjektu", "evidence": "hypotetický scénář"},
       {"label": "balkon navíc", "amount_czk": -250000,
        "reason": "subjekt balkon nemá", "evidence": "hypotetický scénář"}
     ]}
  ],
  "income": {"scheduled_rent_czk": 300000, "vacancy_rate": 0.05,
    "other_income_czk": 0, "annual_opex_czk": 45000, "cap_rates": [0.04, 0.05, 0.06]},
  "dcf": {"cashflows_czk": [200000, 220000], "discount_rate": 0.06,
    "terminal_noi_czk": 240000, "terminal_cap_rate": 0.05, "selling_cost_rate": 0.03},
  "cost": {"land_value_czk": 2000000, "replacement_cost_czk": 6000000,
    "physical_depreciation_czk": 1000000, "functional_obsolescence_czk": 200000,
    "external_obsolescence_czk": 0},
  "residual": {"gdv_czk": 30000000, "development_costs_czk": 19000000,
    "finance_costs_czk": 1000000, "developer_profit_czk": 5000000}
}
```

U `comparative` je nutné unikátní `id`, `price_basis` (`asking` = nabídka, `sale` = doložený prodej), `price_czk`,
`source`, kladná `weight` a `adjustments` (prázdné jen při skutečné shodě).
Korekce obsahuje `label`, `amount_czk`, `reason`, `evidence`. Volitelná `duplicate_group`
označuje tentýž objekt; opakovaná skupina vyvolá chybu. Nabídky/prodeje se shrnou odděleně.
U `dcf` zadat právě `terminal_sale_czk`, nebo dvojici `terminal_noi_czk`/`terminal_cap_rate`.
Prodejní náklady zadat i při nule. Toky jsou roční platby na konci období; pro nepravidelné
toky použít jiný ověřený model a časování vysvětlit. Záporné dílčí toky jsou přípustné.
Při validační chybě napravit vstup; nevymýšlet chybějící tržní číslo pro obejití kontroly.
