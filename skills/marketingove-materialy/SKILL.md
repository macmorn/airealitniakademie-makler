---
name: marketingove-materialy
description: Marketing nemovitosti přes VisuGenie v jednom vedeném postupu: vybrat, seřadit a upravit fotky do inzerátu (vylepšit, vyčistit, virtuální home staging), video prohlídka a klipy z fotek, příspěvky a reels na Instagram a Facebook, půdorys z náčrtu a web nemovitosti. Použij vždy, když makléř chce „upravit / vylepšit fotky“, „vybrat fotky do inzerátu“, „marketing nemovitosti“, „video“, „příspěvek“, „post na sociální sítě“, „web / stránku nemovitosti“, „změnit moje údaje, logo, barvy“, nebo anglicky edit / enhance / stage listing photos, property video, social media post, property website, listing marketing; i když VisuGenie nezmíní. Nepiš vlastní kód ani artefakt, použij tento postup. Vždy začíná fotkami; nic nezveřejní ani nezaplatí bez souhlasu.
---

# Marketingové materiály k nemovitosti

Provedeš makléře od hromádky fotek k hotovým materiálům: **upravené fotky** ve správném
pořadí, **video prohlídka**, **příspěvky na sociální sítě**, **vizualizovaný půdorys**
a **web nemovitosti**. Všechno vzniká ve službě VisuGenie přes její konektor; ty vybíráš,
řadíš, kontroluješ, hlídáš ceny a ukládáš výsledky do složky nemovitosti.

**Fotky jsou základ všeho.** Video, příspěvky i web se dělají z fotek, a z upravených
vycházejí výrazně lépe. Proto postup vždy začíná nahráním fotek, výběrem a úpravou,
a ostatní materiály přicházejí až potom. Půdorys je jediná výjimka: potřebuje náčrt nebo
výkres, ne fotky, a smí běžet souběžně.

Než začneš, přečti [pravidla](../../references/pravidla.md), [styl](../../references/styl.md)
a [složku nemovitosti](../../references/slozka.md). Práci s konektorem popisuje
[visugenie.md](references/visugenie.md), fotky [fotky.md](references/fotky.md), ostatní
materiály [vystupy.md](references/vystupy.md).

**Nejdřív urči nemovitost** podle kroku [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech).
Na Google Disku pracuj v [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie).
**Každý výstup hned ulož** podle [Uložení](../../references/slozka.md#uložení)
(`zaznamenat … --vystup marketing`).

## Pořadí kroků

```
0. Konektor a předplatné        → bez nich nic dalšího
1. Nemovitost a projekt         → jedna nemovitost = jeden projekt ve VisuGenie
2. Co chcete vytvořit           → výběr z pěti materiálů, plán do marketing/plan.md
3. Fotky: nahrát, vybrat, seřadit, upravit   → vždy, a vždy první
4. Půdorys                      → když je náčrt nebo výkres (smí běžet souběžně s krokem 3)
5. Video prohlídka              → z upravených fotek
6. Příspěvky na sociální sítě   → z upravených fotek, případně z klipů videa
7. Web nemovitosti              → nakonec: fotky, video, půdorys a texty už jsou hotové
8. Uložit a předat
```

Když už část hotová je (`marketing/plan.md`, `marketing/fotky.json`), navaž tam, kde práce
skončila, a jednou větou řekni kde. Nic hotového nedělej znovu, protože každá akce stojí kredity.

## Jen změna údajů makléře

Když makléř chce jen změnit své údaje („změnil se mi telefon“, „nové logo“, „jiné barvy“,
„přešel jsem do jiné kanceláře“, „aktualizuj moje údaje“), nemovitost neurčuj a plán nedělej.
Udělej krok 0, pak jen [profil a značku](references/vystupy.md#profil-makléře-a-značka-před-prvním-příspěvkem)
s tím, co se změnilo, ulož do VisuGenie i do `makler.md` a řekni, že nové příspěvky a weby
už použijí nové údaje. Už zveřejněný web se změní až po novém zveřejnění: nabídni ho, ale
nezveřejňuj bez pokynu.

## 0. Konektor a předplatné

Podle [visugenie.md](references/visugenie.md#je-konektor-připojený): zjisti, jestli máš nástroje
konektoru VisuGenie (`check_subscription` a další). Když ne, proveď makléře připojením a skonči,
dokud nebude připojený. Pak vždy jako první volání `check_subscription`. Bez předplatného řekni,
že úpravy, videa, příspěvky ani web bez něj nejdou, dej odkaz `app_url` a skonči.

## 1. Nemovitost a projekt

Přečti `nemovitost.md`, `inzerat.md` / `inzerat.json`, `oceneni.md` (doporučená nabídková
cena), `makler.md` a `marketing/`. Jedním blokem napiš, co jsi převzal.

Najdi projekt nemovitosti ve VisuGenie (`list_projects` podle ulice), nebo ho založ
(`create_project`). Název projektu je **adresa** („Vinohradská 12, Praha 2“), nikdy
příjmení klienta, protože projekt čtou i web a příspěvky. Číslo projektu zapiš do
`marketing/plan.md`. Údaje inzerátu (adresa, dispozice, plocha s typem, cena, prodej /
pronájem) pošli do projektu přes `update_project`; web a příspěvky je čtou odtud.

## 2. Co chcete vytvořit

Zeptej se jednou otázkou a nabídni všech pět materiálů s tím, co který potřebuje:

| Materiál | Potřebuje | Poznámka |
|---|---|---|
| Upravené fotky do inzerátu | fotky nemovitosti | vždy; základ všeho ostatního |
| Video prohlídka | upravené fotky | hotové video z klipů s hudbou, volitelně hlas a titulky; na šířku i na výšku (reels) |
| Příspěvky na sociální sítě | upravené fotky, text inzerátu | přednostně animované s klipem v pozadí; kanály a formáty vybere makléř |
| Vizualizovaný půdorys | náčrt na papíře vyfocený, sken nebo výkres | čistý výkres, zařízení, 3D, plochy místností |
| Web nemovitosti | fotky, ideálně i video a půdorys | placený AI text, zveřejnění jen na pokyn |

Ve stejné otázce se zeptej na **podobu fotek**:

- **jak je:** jen vyčistit a vylepšit fotky (světlo, barvy, rovné čáry, úklid drobností), nebo
- **i s vizualizacemi:** k tomu ukázat, jak by nemovitost mohla vypadat (virtuální zařízení
  prázdných místností, jiný nábytek, vizualizace po rekonstrukci). Vizualizace stojí v inzerátu
  vždy vedle originálu a stažená kopie nese popisek „Vizualizace“.

Výběr zapiš do `marketing/plan.md` (vzor v [vystupy.md](references/vystupy.md#plán)).
Hned potom odhadni cenu plánu a nech schválit **rozpočet kreditů** na nemovitost
([rozpočet](#rozpočet-kreditů-a-souhlas)).
Když makléř chce web nebo příspěvky dřív, než jsou fotky upravené, řekni jednou větou, že
výsledek bude slabší, a doporuč nejdřív fotky. Rozhodnutí je jeho.

## 3. Fotky: nahrát, vybrat, seřadit, upravit

Nejdůležitější krok. Celý postup je v [fotky.md](references/fotky.md). V kostce:

1. **Získej fotky:** z `fotky/` na Disku, z příloh konverzace nebo z disku. Bez ptaní na
   přílohy, když fotky ve složce jsou.
2. **Hned je všechny nahraj do VisuGenie** do projektu nemovitosti
   ([cesty nahrání](references/visugenie.md#nahrání-fotek)). VisuGenie každou fotku rozpozná
   a posoudí; to je podklad pro výběr.
3. **Vyber a seřaď:** prohlédni každou fotku sám, vyřaď slabé a duplicitní, navrhni, které
   fotky půjdou ven (inzerát, exposé, web) a v jakém pořadí, a nech makléře potvrdit.
   Vizualizace stojí hned za originálem téže místnosti. Zapiš do `marketing/fotky.json`
   a vybrané fotky zařaď i do sekce **Exposé** projektu ve VisuGenie
   ([fotky.md](references/fotky.md#exposé-ve-visugenie)); pořadí drží jen `fotky.json`.
4. **Zkontroluj pořadí skriptem** `scripts/poradi.py` (pravidla portálů, počty, názvy souborů).
5. **Úpravy podle VisuGenie:** u každé vybrané fotky `get_photo_options`, verdikt
   a doporučené úpravy; dávku spusť `run_actions` v rámci rozpočtu, každý výsledek zkontroluj
   očima (`look_at_image`): stavba místnosti (zdi, okna, dveře) se nesmí změnit. Nepovedený
   výsledek jednou oprav sám (`free_edit`), pak ulož do `fotky/upravene/` v pořadí inzerátu.
6. **Vizualizace**, jen když je makléř chtěl: nad upravenou fotkou, zařazené do výběru hned
   za originál, stažená kopie s popiskem (`download_with_label`) ([poctivost úprav](references/fotky.md#poctivost-úprav)).
7. **Druhé kolo** jen tam, kde to má smysl: volná úprava (`free_edit`) toho, co makléř popíše.

Krok je hotový, až makléř řekne, že fotky jsou v pořádku. Pak nabídni další materiály z plánu.

## 4.–7. Další materiály

Postupy jsou v [vystupy.md](references/vystupy.md):

- [Půdorys](references/vystupy.md#půdorys): z náčrtu čistý výkres, zařízený nebo 3D půdorys
  a čtení místností s plochami. Plochy z půdorysu nikdy nepřepisují plochy z dokladů.
- [Video prohlídka](references/vystupy.md#video-prohlídka): výběr záběrů z upravených fotek,
  klipy, verze pro portál bez reklamy.
- [Příspěvky](references/vystupy.md#příspěvky-na-sociální-sítě): poprvé nejdřív
  [profil a značka](references/vystupy.md#profil-makléře-a-značka-před-prvním-příspěvkem)
  (jméno, kontakt, kancelář, portrét, průhledné logo, barvy z webu makléře), pak příležitost, kanály,
  formáty, 2–3 návrhy, povinné údaje (PENB, cena, makléř s IČ).
- [Web nemovitosti](references/vystupy.md#web-nemovitosti): text od VisuGenie, úpravy
  zdarma, kontrola očima, zveřejnění jen na výslovný pokyn.

## Rozpočet kreditů a souhlas

Kredity se neschvalují po jednotlivých dávkách, ale **jednou na nemovitost jako rozpočet**:

1. **Odhad:** po kroku 2 sečti cenu plánu podle balíčků v [visugenie.md](references/visugenie.md#rozpočet-kreditů)
   (např. „úprava 10 fotek“, „video prohlídka 30 s“, „2 příspěvky“). Ceny ber jen
   z odpovědí konektoru (`get_photo_options`, `get_video_options`, `get_post_options`,
   `list_property_sites`), nic nevymýšlej. Odhad ukaž po materiálech, se součtem a se
   zůstatkem z `check_subscription`.
2. **Schválení:** zeptej se jednou: „Schválíte na tuto nemovitost rozpočet <součet> kreditů?“
   Makléř může částku změnit. Schválený rozpočet a čerpání zapiš do `marketing/plan.md`.
3. **Čerpání:** v rámci rozpočtu spouštěj placené akce bez dalšího ptaní, ale před každou
   dávkou jednou větou řekni, co spouštíš a kolik to stojí, a po ní, kolik zbývá z rozpočtu.
   Jedno automatické opakování nepovedeného výsledku (změněná stavba místnosti, deformace)
   se počítá do rozpočtu; druhé opakování téže fotky jen se souhlasem.
4. **Vyčerpání:** když by další akce rozpočet překročila, zastav se, řekni, co je hotové,
   co zbývá a kolik je potřeba, a požádej o navýšení. Bez nového schválení nic placeného
   nespouštěj.
5. Když kredity na účtu nestačí ani na schválený rozpočet, řekni, kolik chybí a že se dobíjejí
   v aplikaci VisuGenie.

Nic nezveřejňuj a nikam neposílej. Příspěvky makléř vkládá sám, web zveřejníš jen na jeho
výslovný pokyn. Rozpočet se týká kreditů, ne zveřejnění.

## 8. Uložit a předat

Ulož `marketing/plan.md` se stavem každého materiálu, zaznamenej práci
(`zaznamenat "<složka>" --vystup marketing`) a makléři napiš:

- co je hotové a kde to leží (`fotky/upravene/`, `marketing/…`), odkazy na web a do aplikace,
- kolik kreditů se celkem spotřebovalo,
- co zbývá z plánu a co je k ověření (např. plochy z půdorysu proti dokladům, označení vizualizací),
- 2–3 další kroky: inzerát z hotových fotek (`napsat-inzerat`), další příspěvek k jiné
  příležitosti (prohlídka, sleva, prodáno), zveřejnění webu.
