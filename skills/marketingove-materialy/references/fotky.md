# Fotky: nahrát, vybrat, seřadit, upravit

Fotky rozhodují, jestli si zájemce inzerát otevře, a stojí na nich video, příspěvky i web.
Proto se dělají první a pečlivě. Postup má čtyři části: nahrát všechno, vybrat nejlepší,
seřadit, upravit podle VisuGenie.

## 1. Nahrát všechno hned

Nahraj **všechny** fotky, které makléř má, ne jen ty, které by šly do inzerátu
([cesty nahrání](visugenie.md#nahrání-fotek)). Nahrání a rozbor jsou zdarma a VisuGenie
u každé fotky řekne typ, místnost a verdikt, což je podklad pro výběr.

Pak zavolej `get_photo_options` s `asset_id` všech nahraných fotek (stav „analysing“:
zavolej znovu za chvíli). Každou fotku si prohlédni i sám (`look_at_image` nebo přes konektor
Google Drive).

## 2. Vybrat

**Vyřaď** a u každé vyřazené uveď jedním slovem proč:

- rozmazané, křivé tak, že to úprava nespraví, hodně tmavé nebo přepálené,
- duplicity a téměř stejné záběry (nech lepší z nich),
- lidi, zvířata, čitelné SPZ, osobní dokumenty, fotky rodiny, cokoli s textem nebo kontakty,
- fotky jiné nemovitosti, výhledy, které z bytu nejsou, cizí pozemky jako hlavní motiv,
- detaily bez informace (vypínač, kus zdi), selfie v zrcadle, fotky s datem v rohu.

**Pokryj místnosti:** každá obytná místnost aspoň jednou, kuchyň a koupelna vždy, k tomu
dům nebo vchod zvenku, balkon / terasa / zahrada, sklep, parkování, výhled, okolí. Slabou
místnost (malý sklep, neopravená část) zahrň jednou poctivě; vynechat ji úplně působí jako
zatajování.

**Kolik:**

| Nemovitost | Do inzerátu | Poznámka |
|---|---|---|
| Byt 1+kk až 2+kk | 12–18 | |
| Byt 3+kk a víc | 15–25 | |
| Rodinný dům | 25–40 | víc exteriéru, zahrada, okolí |
| Pozemek | 8–15 | hranice, přístup, okolí, sítě |
| Pronájem | o něco méně | stačí pokrýt místnosti |

Minimum portálů: Sreality 3 fotky (aspoň jeden interiér a jeden exteriér), Bezrealitky 5.
Když fotky na pokrytí nestačí, řekni, co chybí („chybí koupelna a pohled na dům“), a nabídni
pokračovat s tím, co je, nebo počkat na dofocení.

**Tip k dofocení**, když makléř fotí sám: na šířku, z výšky hrudníku, z rohu místnosti,
svislé čáry svisle, všechna světla rozsvícená a okna otevřená do světla, uklizeno, bez lidí
a aut před domem. Nejlepší světlo: interiér přes den, exteriér ve slunci za zády fotografa.

## 3. Seřadit a určit, co jde ven

Výběr v `fotky.json` je sada, která jde ven: na portál, do exposé i na web. Co v něm není,
zůstává jen ve složce. Pořadí vypráví prohlídku, jak by jí prošel zájemce:

1. **Titulní fotka:** nejsilnější záběr nemovitosti samotné. U domu obvykle dům zvenku,
   u bytu obývací pokoj nebo výhled; nikdy půdorys, mapa, koláž ani PENB.
2. Obývací část a kuchyň (nejvíc zájmu, nejlépe zrekonstruované místnosti napřed).
3. Ložnice, dětské pokoje, pracovna.
4. Koupelna a WC.
5. Balkon, terasa, zahrada, výhled.
6. Dům, vchod, společné prostory, sklep, parkování.
7. Okolí a lokalita.
**Vizualizace stojí hned za originálem** téže místnosti (originál první). Na titulní místo
vizualizace nepatří.

8. Půdorys (Sreality ho dovoluje od 2. pozice; obvykle na konec fotek, nebo na 2. místo,
   když je dispozice hlavní předností). Štítek PENB nejdřív na 3. pozici.

Návrh ukaž jednou tabulkou (pořadí, náhled souboru, místnost, proč tady) a seznamem
vyřazených. Makléř může pořadí měnit; jeho volba platí.

Výběr zapiš do `marketing/fotky.json` podle [vzoru](../assets/fotky-priklad.json) a zkontroluj:

```bash
python3 <cesta ke skillu>/scripts/poradi.py "<složka>/marketing/fotky.json"
```

Chyby oprav (titulní půdorys nebo vizualizace, PENB moc brzy, málo fotek, chybí interiér nebo
exteriér, duplicitní soubory, vizualizace bez originálu ve výběru). Upozornění makléři vysvětli. Skript vypíše i názvy souborů pro
`fotky/upravene/` (`01-obyvaci-pokoj.jpg` …), ať se fotky na portál nahrávají ve správném pořadí.

### Exposé ve VisuGenie

Každý projekt má ve VisuGenie sekci **Exposé**, **Koncepty** a **Archiv**. Exposé říká jen,
**které** fotky do nabídky patří, ne v jakém pořadí. Potvrzený výběr tam zařaď přes
`set_expose(project_id, photo_ids, only_these=true)`, ať aplikace pracuje se stejnou sadou:
vybrané fotky jdou do Exposé, ostatní z něj odejdou (nic se nemaže). Co v Exposé je, ukáže
`get_expose(project_id)`; na začátku práce ho přečti a porovnej s `fotky.json`. Po úpravách zařaď do Exposé upravené výsledky a vizualizace.

**Pořadí drží jen `fotky.json`** na Disku. Názvy souborů v `fotky/upravene/` ho nesou pro portál;
web má vlastní pořadí galerie, které mu předáš při tvorbě webu ([web](vystupy.md#web-nemovitosti)).
Když makléř pořadí později změní, uprav `fotky.json`, přejmenuj kopie a nabídni srovnat
galerii webu.

Stejné pořadí z `fotky.json` předávej i do slotů příspěvků a do galerie webu.

## 4. Upravit podle VisuGenie

Úpravy jsou to, co materiály posune nejvíc. Postupuj takhle:

1. Pro vybrané fotky ukaž jednu tabulku [tří věcí](visugenie.md#tři-věci-ke-každé-fotce):
   verdikt a doporučené úpravy s cenami. Fotky, které VisuGenie bere jako dobré, označ.
2. **Navrhni jednu dávku:** doporučené úpravy všech vybraných fotek, se součtem kreditů.
   Zvlášť nabídni, co doporučené není, ale dává smysl (např. obloha u exteriéru za šedého dne).
   U akce s `needs` se zeptej na každou volbu a jmenuj povolené hodnoty.
3. Po jasném ano `run_actions`, pak `get_results`.
4. **Každý výsledek si prohlédni** (`look_at_image`) a porovnej s originálem: nezměnila se
   dispozice, okna, podlahy, výhled? Nevznikly chyby (zkroucené rovné čáry, nesmyslné
   předměty, rozmazaný text)? Co nesedí, řekni a nabídni opakování (stojí znovu).
5. **Druhé kolo** podle přání makléře: `free_edit` pro změnu popsanou slovy (odstranit
   kabel, uklidit linku, zavřít WC prkénko). S rámečkem podle pokynů konektoru: rámeček si
   urči sám z obrázku a před spuštěním ho zkontroluj s mřížkou.
6. Výsledky ulož (níže), doplň do `fotky.json` `vysledek` a `vysledek_asset_id` a zařaď je do
   [Exposé](#exposé-ve-visugenie).

### Poctivost úprav

Upravená fotka musí ukazovat skutečnou nemovitost. Klamavá inzerce je zakázaná
(§ 4–5 zák. 634/1992 Sb.), a zájemce, který na prohlídce uvidí něco jiného, makléři nevěří.

| V pořádku | Jen s označením „vizualizace“ | Nedělat |
|---|---|---|
| světlo, barvy, rovné čáry, obloha za šedého dne, úklid drobností, rozsvícení světel | virtuální zařízení prázdné místnosti, jiný nábytek, jiná barva stěn, večerní nálada, vizualizace po rekonstrukci | zakrýt vady (praskliny, vlhkost, poškozené podlahy), změnit výhled, okna, dispozici, pevné vybavení, okolní stavby, plochy |

Vizualizace dělej, jen když je makléř na začátku chtěl ([krok 2](../SKILL.md#2-co-chcete-vytvořit)).

- **Popisek na stažené kopii:** VisuGenie u obrázků žádný štítek vizualizace nevede. Popisek
  se dává jen na staženou kopii: `download_with_label(image_id, text="Vizualizace")` (v aplikaci
  „Add label“). Tu kopii ulož do `fotky/upravene/` místo kopie bez popisku.
- **Web a příspěvky popisek nenesou.** Na webu dej k vizualizaci do popisku obrázku nebo do
  textu větu „Ilustrační vizualizace“ přes `edit_property_site`; u příspěvku ji dej do popisku
  (caption) a do textu přes `edit_post`. Hlídej to sám, nic to neudělá za tebe.
- **Ve `fotky.json`** dostane vizualizace vlastní řádek s `"vizualizace": true` a `"original"`
  = pořadí originálu téže místnosti. Originál musí být ve výběru taky, hned před ní.
- **Obě fotky jdou ven spolu:** v inzerátu, exposé i na webu originál a vedle něj vizualizace
  s větou „Ilustrační vizualizace“ (nebo „virtuálně zařízeno“).
- Když si makléř přeje úpravu z posledního sloupce, odmítni ji jednou větou s odkazem na
  klamavou inzerci a nabídni poctivou variantu (např. vizualizaci po opravě s označením).

## Uložení

- Upravené fotky do `fotky/upravene/` s názvem podle pořadí, který vypíše `poradi.py`
  (`01-obyvaci-pokoj.jpg`, vizualizace `02-obyvaci-pokoj-vizualizace.jpg`). Fotka, která úpravu nepotřebovala, se zkopíruje pod stejným
  schématem, ať je ve složce celá sada pro portál.
- Originály v `fotky/` zůstávají beze změny (Claude je nevytvořil, nesmí je měnit).
- Exposé projektu ve VisuGenie drží stejný výběr jako `fotky.json` (bez pořadí).
- `marketing/fotky.json` drží výběr, pořadí, `asset_id` originálu i výsledku a stav. Další
  materiály berou fotky odtud a nic se znovu nenahrává.
- Po uložení řekni, kde sada leží, a že je připravená pro inzerát (`napsat-inzerat`).
