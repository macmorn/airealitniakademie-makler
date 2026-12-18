# Další materiály: půdorys, video, příspěvky, web

Všechny tyto materiály berou fotky z `marketing/fotky.json` (upravené, v pořadí inzerátu);
Exposé projektu ve VisuGenie obsahuje stejné fotky, ale pořadí nedrží.
Když fotky upravené nejsou, řekni jednou větou, že výsledek bude slabší, a nabídni je nejdřív
upravit ([fotky.md](fotky.md)).

## Plán

`marketing/plan.md` drží, co makléř chce a jak daleko práce je. Přepisuje se celý.

```markdown
# Marketing – Vinohradská 12, Praha 2

- Projekt VisuGenie: 1234
- Datum: 16. 12. 2026

| Materiál | Chce | Stav | Kde |
|---|---|---|---|
| Upravené fotky | ano | hotovo (18 fotek) | fotky/upravene/ |
| Půdorys | ano | čeká na náčrt | |
| Video prohlídka | ano | nezačato | |
| Příspěvky | Instagram, Facebook | nezačato | |
| Web nemovitosti | ano | nezačato | |

Rozpočet kreditů: schváleno 120 (16. 12.), utraceno 46, zbývá 74
K ověření: …
```

## Půdorys

**Potřebuje** náčrt na papíře vyfocený shora, sken nebo digitální výkres. Fotky místností
nestačí. Když náčrt není, řekni, jak ho připravit:

- celá dispozice na jednom listu, ideálně na čtverečkovaném papíře, propiska nebo fix,
- zdi jako silné čáry, dveře a okna vyznačené, každá místnost pojmenovaná,
- rozměry nebo plochy místností, pokud je makléř zná (z dokladu, nebo změřené),
- vyfotit kolmo shora za denního světla, celý list v záběru, bez stínu a bez perspektivy.

**Postup:**

1. Nahraj náčrt jako fotku do projektu. VisuGenie ho rozpozná jako půdorys a v
   `get_photo_options` nabídne jeho akce: vyčištění do profesionálního výkresu, zařízení
   nábytkem, 3D vizualizaci a čtení místností s plochami.
2. **Čistý výkres první**, když jde o ruční náčrt: z něj vycházejí další kroky lépe.
3. **Čtení místností** (`floorplan.read`, trvá několik minut): výsledné plochy podej přesně,
   jak přišly, i se zdrojem (`written` z výkresu, `typed` zadané, `calculated` spočítané
   z kresby). Nesčítej je a neopravuj. **Plochy z půdorysu nikdy nepřepisují plochy z dokladů**
   (LV, kolaudace, prohlášení vlastníka): když se liší, ukaž obě a nech makléře rozhodnout.
4. **Snímek půdorysu** (v aplikaci Snapshot): rychlá a cenná vizualizace přečteného půdorysu
   do inzerátu. `get_floor_plan_settings` vypíše, co jde zobrazit a skrýt (např. názvy
   místností, plochy, rozměry, nábytek, popisky). Ukaž makléři nastavení slovy, doporuč čistou
   variantu pro portál (názvy a plochy místností ano, technické značky ne) a na zbytek se zeptej
   jednou otázkou. Uložená nastavení změň `change_floor_plan_settings`, snímek udělej
   `snapshot_floor_plan(plan_id, switches, mode)` ve 2D, případně i 3D (`mode="3d"`, s kamerou
   a řezem podle nabídky nástroje). Snímek si prohlédni dřív, než ho ukážeš.
5. Zařízení nábytkem a 3D: nabídni jako doplněk (stojí kredity), hlavně u prázdných bytů
   a novostaveb. Je to vizualizace: v inzerátu s označením.
6. Ulož do `fotky/upravene/` jako `pudorys.jpg`, `pudorys-zarizeny.jpg`, `pudorys-3d.jpg`
   a plochy místností do `marketing/pudorys.md` se zdrojem každé plochy.

Na Sreality patří půdorys nejdřív na 2. pozici fotek (viz [pořadí](fotky.md#3-seřadit-a-určit-co-jde-ven)).

## Video prohlídka

Video prohlídka je jedno hotové video: klip z každé vybrané fotky, za sebou v pořadí
prohlídky, s hudbou, volitelně s hlasem a titulky. Celé vzniká ve VisuGenie
(`get_video_options`, `create_walkthrough`, `get_walkthrough`, `add_voiceover`, `redo_shot`).
Video si nestříhej ani neskládej sám kódem. Složitější video (vlastní záběry makléře,
dron s vyznačeným domem, animované popisky) tato verze neumí: řekni to jednou větou
a nabídni prohlídku z fotek.

1. **Vyber záběry** z upravených fotek (`vysledek_asset_id`, nikdy originál), v pořadí
   prohlídky. Do videa patří prostory, které prodávají životní styl: příchod (dům nebo vchod),
   obývací část, kuchyň, ložnice, balkon nebo terasa s výhledem, zahrada, bazén, parkování,
   závěr zvenku. **Vynech** záchod, chodbu, technickou místnost a sklep, pokud nejsou
   zvláštností nemovitosti. Obvykle 5–8 záběrů; délka videa = počet záběrů × délka klipu
   (výchozí 6 s, takže 30 s ≈ 5 záběrů).
2. **Možnosti:** `get_video_options` vrátí hudbu, hlasy a jazyky, tóny, styly titulků, formáty,
   limity a klipy, které prohlídka přijme (`clips_allowed`), s cenou za klip.
3. **Pohyb ke každému záběru:** z `get_photo_options` vezmi `suggested_camera_move`. Má-li
   `action` a ta je v `clips_allowed`, použij ji. Jinak vyber nejbližší pohyb kamery; `still`
   (fotka bez pohybu) je zdarma a hodí se pro půdorys nebo detail.
4. **Formát:** na šířku 16:9 pro portál a web, na výšku 9:16 pro reels a příběhy. Každý formát
   je samostatné video a platí se zvlášť: nabídni oba jen tam, kde je makléř použije.
5. **Ukaž plán:** seznam záběrů (pořadí, místnost, pohyb), hudbu, formát, cenu za klip a součet.
   V rámci rozpočtu pak `create_walkthrough(project_id, shots=[{asset_id, action, seconds}],
   music_id, aspect_ratio)` a jednou větou řekni, co se spustilo a kolik zbývá.
6. **Čekej** přes `get_walkthrough` (každých 30–60 s): `making_clips`, `stitching`, `ready`.
   Když některý záběr selže, kredity za něj se vrátí; nabídni `redo_shot` se stejným nebo jiným
   pohybem. Hotové video si prohlédni (náhled klipů) dřív, než ho ukážeš.
7. **Hlas a titulky** (volitelně): `add_voiceover` bez `script` napíše text z popisu projektu
   zdarma (předej `description` z `inzerat.md`, když projekt popis nemá). Text ukaž makléři,
   zkontroluj ho proti [pravidlům](../../../references/pravidla.md) (žádné superlativy, žádné jméno
   vlastníka, cena jen konečná) a po schválení zavolej znovu se `script` (placené za klip).
   Čeština má zatím jeden hlas.
8. **Ulož** video do `marketing/video/` jako `prohlidka-16x9.mp4` a `prohlidka-9x16.mp4`;
   odkazy na jednotlivé klipy z `get_walkthrough` si zapiš, hodí se do příspěvků
   (animovaný příspěvek, slot pro klip).
9. **Verze pro portál** (Sreality přijímá video, ale bez reklamy): bez loga, kontaktů a textu
   s výzvou. Verze pro sociální sítě smí mít značku makléře.

## Profil makléře a značka (před prvním příspěvkem)

Příspěvky a web vyplňují údaje o makléři a kanceláři z účtu VisuGenie: jméno do podpisu,
kontakt, logo, portrét a barvy. Aplikace je chce vyplněné dřív, než vznikne první příspěvek;
dovednost dělá totéž. Před **prvním** příspěvkem (a před webem, když ještě nebyl) zavolej
`get_brand_kit`: vrátí značku i údaje makléře a seznamy `missing` (chybí, barvy jsou povinné)
a `worth_adding` (stojí za doplnění). Projdi je s makléřem:

| Údaj | Kde ve VisuGenie | Co platí |
|---|---|---|
| Jméno a příjmení | profil | jak se makléř podepisuje |
| Pracovní pozice | profil | např. „realitní makléř“ |
| Telefon a kontaktní e-mail | profil | pracovní, ne soukromé |
| Kancelář (firma) | profil | jak se uvádí v inzerci; IČ drží `makler.md` a do popisku ho dáváš ty |
| Portrét (odznak makléře) | značka | aktuální fotka obličeje, klidné pozadí; jen když ho návrhy chtějí |
| Logo | značka | **průhledné pozadí** (PNG nebo SVG), ne logo na bílém nebo barevném obdélníku |
| Barvy | značka | hlavní, doplňková a podkladová |

1. **Porovnej s `makler.md`.** Co ve VisuGenie chybí, doplň z `makler.md` a ukaž makléři
   ke schválení. Co se liší (jiný telefon, jiná firma), ukaž obě hodnoty a nech vybrat.
2. **Vše vyplněné:** shrň to jedním blokem a zeptej se, jestli to pořád platí. Makléř, který
   změnil kancelář nebo telefon, to tady opraví.
3. **Barvy a logo chybí:** zeptej se na adresu webu makléře nebo kanceláře (je-li v
   `makler.md`, převezmi ji). `read_brand_from_website(url)` navrhne barvy a logo; nic
   neukládá a smí ho volat jen správce týmu. Návrh ukaž, nech
   potvrdit nebo opravit a teprve pak ulož. Bez webu se zeptej na barvy a logo přímo.
4. **Logo zkontroluj:** když umíš spouštět kód, stáhni ho a ověř průhlednost
   (`python3 -c "from PIL import Image; im=Image.open('<logo>'); print(im.mode, im.getextrema()[-1] if im.mode in ('RGBA','LA') else 'bez průhlednosti')"`).
   Bez průhlednosti, nebo když jsou rohy loga plné barvy, řekni to a požádej o verzi
   s průhledným pozadím (obvykle ji má grafik nebo jde stáhnout z webu jako PNG / SVG).
   Neprůhledné logo do příspěvku nedávej.
5. **Ulož** potvrzené údaje `set_brand_kit`: `colours` (primary, accent, surface), `logo_url`,
   `photo_url` (portrét) a `badge` (first_name, last_name, professional_title, company_name,
   phone_number, contact_email). Změny zapiš i do `makler.md` (adresa webu, barvy, kontakty),
   ať se na ně příště neptáš. Měň jen to, co makléř potvrdil.

`create_post` pak sám doplní do příspěvku jméno, pozici, telefon, e-mail a kancelář makléře
a zapne portrét, stejně jako aplikace. IČ do popisku dáváš ty.

Stejný postup běží i kdykoli později, když makléř řekne, že se jeho údaje změnily
([jen změna údajů](../SKILL.md#jen-změna-údajů-makléře)).

Makléř může profil přeskočit; řekni jednou větou, co v příspěvku bude chybět (podpis, logo,
barvy značky), a pokračuj.

## Příspěvky na sociální sítě

0. **Značka:** před prvním příspěvkem [projdi profil a značku](#profil-makléře-a-značka-před-prvním-příspěvkem).
1. **Zeptej se najednou** na příležitost (nově v nabídce, den otevřených dveří, sleva,
   rezervováno, prodáno), kanály (Instagram, Facebook, …) a jaký tón a styl chce (věcný,
   prémiový, rodinný …). **Výchozí je animovaný příspěvek s klipem v pozadí**: na sociálních
   sítích upoutá víc než statický. Nabídni ho jako doporučení; statický dělej, jen když ho
   makléř chce nebo návrh animaci nemá. Ze 2–3 návrhů v kroku 2 vybírej přednostně ty
   s animací (`has_animation`).
2. `get_post_options` s projektem: kanály a jejich formáty (čtverec, na výšku 4:5, příběh
   a reels 9:16, na šířku). Doporuč formáty podle kanálů a vyber 2–3 návrhy (šablony), které
   sedí k příležitosti, stylu a počtu fotek. Makléř vybere.
3. Do slotů dej upravené fotky: titulní fotku do hlavního, další podle pořadí inzerátu.
   Když návrh chce logo nebo portrét makléře, musí být v profilu a značce (krok 0).
   **Animovaný příspěvek potřebuje nejdřív klip**, který bude jeho pozadím:
   - Je-li už klip z té fotky (video prohlídka, `project_clips` v `get_post_options`), použij ho.
   - Jinak ho vytvoř dřív než příspěvek: z upravené fotky (`vysledek_asset_id`) přes
     `get_photo_options` → `clips`, nabídni nejdřív `suggested_camera_move`, pak ostatní
     pohyby kamery a efekty s cenami, po ano `run_actions`
     a počkej na výsledek (`get_results`, minuta až dvě). Ulož ho do `marketing/video/`.
   - Teprve pak `create_post` s `animated=true` a klipem v `clips` pro slot pozadí.
   Cenu klipu řekni spolu s cenou příspěvku, ať makléř vidí celkový součet.
4. Text: popis z `inzerat.md` jako `listing_text`, přání ke stylu do `brief` (konektor je
   připojí k textu). Uveď cenu podle `terms` a po ano `create_post`, pak `get_post`
   každých 30 sekund, dokud není text hotový.
5. **Zkontroluj text a popisky** (captions) proti [pravidlům](../../../references/pravidla.md):
   třída PENB (G, když průkaz chybí), jedna konečná cena, jméno makléře a firma s IČ
   v popisku, žádné jméno vlastníka, žádné superlativy ani diskriminace. Vizualizace jen s originálem vedle a s větou
   „Ilustrační vizualizace“ v popisku i v textu (příspěvek ji sám nepřidá). Opravy přes `edit_post` (zdarma, nikdy znovu `create_post`).
6. `render_post` pro všechny formáty najednou (na zkušebním tarifu je jen jedno stažení),
   `get_post_files`, **prohlédni si náhledy sám** (oříznutý text, špatný výřez fotky,
   nečitelná cena) a oprav, pak je ukaž makléři. Video: `render_post` s `video=true`,
   trvá i několik minut.
7. Ulož soubory do `marketing/prispevky/<datum>-<příležitost>/` (např.
   `2026-12-16-nove-v-nabidce/instagram-4x5.jpg`) a popisky do `popisky.md` ve stejné složce.

8. **Reels:** video prohlídka na výšku (9:16, viz [video](#video-prohlídka)) je hotový reel.
   K němu napiš **tři scénáře** krátkých videí z textu inzerátu, každý jiným úhlem (např.
   „tři věci, které na tomhle bytě překvapí“, „den v tomhle bytě“, „co dostanete za tuto cenu“):
   háček v první větě, 3–5 záběrů s textem na obrazovce, závěr s kontaktem makléře. Jen
   ověřené údaje z inzerátu, bez superlativů. Ulož je do `popisky.md` u příspěvků; natáčí
   je makléř.
9. **Další příležitosti:** při slevě (`price_reduced`), dni otevřených dveří (`open_house`)
   a prodeji (`sold`) nabídni příspěvek s touto příležitostí stejným postupem.

Nic se nezveřejňuje: makléř soubory a popisky vloží sám. Příspěvky pro sociální sítě
nepoužívej jako fotky na portál (portály nechtějí text, logo ani portrét v fotkách).

## Web nemovitosti

Web dává smysl až nakonec: čerpá z upravených fotek, videa, půdorysu a údajů projektu.

1. `list_property_sites`: volné místo pro web a cena AI textu. `get_property_site` pro projekt.
2. Zkontroluj, že projekt má aktuální údaje (`update_project`): web je čte odtud.
3. Ukaž cenu, po ano `generate_property_site` s jazykem (čeština), krátkým zadáním
   (pro koho je nemovitost, co je na ní nejsilnější, tón) a fotkami v pořadí inzerátu
   (`vysledek_asset_id` z `fotky.json`). Galerie webu má vlastní pořadí: po vygenerování
   zkontroluj, že odpovídá `fotky.json`, a případně ho srovnej přes `edit_property_site`.
4. `check_property_site_progress` každých 30 sekund, nejvýš pětkrát; pak řekni, že se ještě
   píše. Hotový koncept shrň: nadpis, oddíly, fotky.
5. **Barvy značky:** nový web je zatím sám nepřevezme. Nastav `config.theme` přes
   `edit_property_site` podle barev z `get_brand_kit`.
6. Úpravy, které makléř chce, přes `edit_property_site` (zdarma). Celý text znovu negeneruj.
7. **Zkontroluj povinné údaje:** třída PENB, konečná cena, makléř s firmou a IČ, u formuláře
   věta o zpracování osobních údajů, žádné jméno vlastníka, u každé vizualizace originál vedle a věta „Ilustrační vizualizace“ (web ji sám nepřidá).
8. `look_at_property_site` (i s `phone=true`), prohlédni obrazovky sám a oprav, co je špatně
   (oříznutý text, slabá titulní fotka, opakující se oddíl). Pak popiš výsledek makléři.
9. **Zveřejni jen na výslovný pokyn** (`publish_property_site`); první zveřejnění zabere
   místo pro web. Odkaz `public_url` zapiš do `marketing/web.md` i do `plan.md`. Stažení
   z webu (`unpublish_property_site`) taky jen na pokyn.
