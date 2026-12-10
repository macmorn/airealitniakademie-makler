# Postup hledání srovnatelných nabídek

## Obsah

- [Zdroje](#zdroje)
- [Hledání na Sreality](#hledání-na-sreality)
- [Detail a fotky](#detail-a-fotky)
- [Co srovnávat a co ne](#co-srovnávat-a-co-ne)
- [Duplicity](#duplicity)
- [Pronájmy](#pronájmy)
- [Regionální kontext](#regionální-kontext)
- [Když se něco nepodaří](#když-se-něco-nepodaří)

## Zdroje

| Zdroj | K čemu | Cenová báze |
|---|---|---|
| Sreality, veřejné stránky | aktivní nabídky k prodeji a pronájmu | `nabidka` |
| Podklady od makléře (export z databáze, report kanceláře, kupní smlouva) | další nabídky, doložené prodeje | `nabidka`, nebo `prodej_dolozeny` s částkou a datem |
| ČÚZK, statistika transakcí (čtvrtletně, XLS) | počty převodů a vývoj v kraji či okrese | jen kontext |
| ČSÚ, Ceny nemovitostí | regionální průměry realizovaných cen | jen kontext |

Ceny jednotlivých prodaných nemovitostí veřejně dostupné nejsou. Kupní smlouvy jsou
ve sbírce listin katastru, ale jejich hromadné čtení neověřujeme a nekupujeme bez pokynu.
Krajské statistiky se do výpočtu nemíchají; uvádějí se jako kontext v `regionalni_kontext`.

Ostatní portály (Bezrealitky, iDNES Reality, RealityMix) ve verzi 1 nečteme sami; jejich
podmínky čtení nejsou ověřené. Když je makléř přinese jako export nebo snímek, zapiš je
s portálem a datem.

## Hledání na Sreality

1. Zapiš profil subjektu a datum. Odkazy a filtry odvoď z webu; neodhaduj ID regionů.
2. Začni stejným typem, dispozicí, vlastnictvím a nejbližší lokalitou. Plochu filtruj
   přibližně ±20 %. Není to korekce ceny, jen výběr. Cenou nefiltruj.
3. Cíl je 12–20 kandidátů a z nich 5–8 nezávislých srovnání. Jakmile je pokrytí dost,
   dál nehledej.
4. Když je jich málo, rozšiřuj **jedno kritérium najednou** v tomto pořadí: sousední
   podobná lokalita → plocha → dispozice nebo stav → u prodejů starší nabídky. Každé
   rozšíření zapiš do `kriteria` s důvodem.
5. Vyřaď sponzorované nabídky z jiné lokality. Ověř skutečnou obec, část a ulici v detailu,
   ne jen název stránky s výsledky.

## Detail a fotky

Otevři detail každého inzerátu, který chceš zařadit. Cenu a parametry ber z detailu,
ne z náhledu ve výsledcích. Zapiš:

- odkaz, ID, portál, datum otevření a stav inzerátu (aktivní, rezervováno …),
- cenu, zda je konečná (provize a DPH), u DV součet plateb, povinné příplatky,
- plochu **s typem** a dílčí plochy, dispozici, vlastnictví, podlaží (NP), výtah,
  konstrukci a stav podle inzerátu,
- které fotky jsi skutečně prohlédl (pořadí a co na nich je) a co jsi zjistil.

Prohlédni aspoň kuchyň, koupelnu, hlavní pokoj a dům nebo společné prostory, pokud jsou
v galerii. Stav zapiš slovními třídami ze slovníku a odděl ho od tvrzení inzerátu.
Vizualizaci nebo virtuální staging nepovažuj za skutečný stav. Náhled, který posuzovanou
věc neukazuje, nestačí. Když se galerie nenačte, nech `fotky_prohlednute` prázdné;
skript to ohlásí.

Kontakty makléřů, celé texty inzerátů ani galerie do výstupu nekopíruj.

## Co srovnávat a co ne

- **Typ plochy** musí být stejný jako u subjektu. Užitnou a celkovou plochu nesrovnávej
  ani nepřepočítávej odhadem.
- **Vlastnictví:** družstevní a osobní byt nesrovnávej bez doložené korekce. Skript na rozdíl
  upozorní; obvykle takové srovnání vyřaď.
- **Cena:** zapiš, co inzerát skutečně uvádí. Nezjištěné poplatky nejsou nula.
  Nepřepočítávej nabídky na „očekávanou prodejní cenu“ paušální slevou.
- **Novostavby:** odděl dokončené, rozestavěné a plánované. Víc bytů z jednoho projektu
  nejsou nezávislá srovnání; zapiš `projekt`, skript ohlásí převahu.
- **Odlehlá cena** se nevyřazuje jen proto, že je vysoká nebo nízká. Vyřaď ji s věcným důvodem
  (jiný stav, jiný typ, chybná plocha).

## Duplicity

Stejný byt bývá inzerován víc makléři nebo pod novým ID. Porovnej lokalitu, plochu,
dispozici, půdorys a fotky. Jistou duplicitu označ `duplicita_s` s ID prvního inzerátu.
Skript sám pozná stejný odkaz nebo ID a upozorní na podobné inzeráty (stejná lokalita
a dispozice, plocha do 1 m², cena do 1 %). Jiný byt ve stejném domě duplicitou není.

## Pronájmy

Zapiš nájemné bez služeb jako `cena_kc`, zálohy na služby a energie do `sluzby_kc`,
parkování zvlášť. Nabízené nájemné není sjednaná nájemní smlouva. Skript počítá
Kč/m² měsíčně z nájemného bez služeb.

## Regionální kontext

Z ČÚZK nebo ČSÚ zapiš jen ukazatel, hodnotu, období, zdroj a odkaz. Do rozpětí
srovnání se nepočítá. Hodí se k větě typu „v kraji se ve 3. čtvrtletí převedlo o x %
bytů víc než před rokem“.

## Když se něco nepodaří

- Stránka nejde otevřít: zapiš mez ověření, pokračuj s ostatním a požádej makléře o export
  nebo snímek s datem a původem.
- Málo srovnání: řekni to; skript rozpětí rozšíří na minimum–maximum a upozorní.
- Rozpor mezi náhledem a detailem: platí detail; rozpor zapiš.
- Nikdy si nevymýšlej výsledky prohlížení, ceny ani plochy.

## Zdroje

- Sreality, Pravidla inzerce: <https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/>
- ČÚZK, statistické údaje o transakcích: <https://cuzk.gov.cz/Katastr-nemovitosti/Statisticke-udaje-o-transakcich.aspx>
- ČSÚ, Ceny nemovitostí: <https://csu.gov.cz/csu/czso/ceny-nemovitosti>
