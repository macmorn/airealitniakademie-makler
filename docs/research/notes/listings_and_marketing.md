# Czech listing (inzerát) conventions, portal requirements and marketing practice (as of 10. 12. 2026)

Scope: Czech Republic only. Primary sources were read in full where possible (Sreality import spec PDF, Sreality "Pravidla inzerce", Bezrealitky "Obchodní podmínky služby Inzerce" PDF, RealityMix "Smluvní podmínky inzerce" PDF, iDNES Reality VOP 2026 PDF, zákon 406/2000 § 7a + § 12a, zákon 40/1995 § 2, MMR guidance on broker identification, MMR letter on NV 366/2013). Anything taken from third-party sites or from inference is marked UNVERIFIED.

## Audit check: AUDIT.md sections 4.2, 4.3, 4.5 (confirm / correct)

### Takeaway
Most claims hold. Changes: the PENB duty is confirmed and has a precise fallback ("nejhorší klasifikační třída", i.e. G); zákon 39/2020 itself does **not** say what an advert must show (the IČO rule comes from an MMR recommendation); "+ provize" and "info v RK" conflict with Sreality's and RealityMix's own price rules; "podíl" is a separate listing type on Sreality, not an ownership value; Sreality has no free title field and caps the description at 3 000 characters.

### Cited Findings
- **4.2 PENB, CONFIRMED.** § 7a odst. 2 písm. d) and odst. 3 písm. c) zákona 406/2000 Sb. require the owner/SVJ/správce, when selling or renting a building, part of one, or a unit, to "zajistit uvedení klasifikační třídy ukazatele energetické náročnosti" in information and advertising materials. Current version shown: verze 37, aktuální znění 20. 11. 2026 – 31. 12. 2026 — [zakonyprolidi.cz 406/2000](https://www.zakonyprolidi.cz/cs/2000-406)
- **4.2 "No PENB" rule, CORRECTED to exact wording.** § 7a odst. 2 písm. e) / odst. 3 písm. d): if the intermediary (zprostředkovatel) did not receive the graphic part of the průkaz, it "uvede v reklamních a informačních materiálech nejhorší klasifikační třídu" — [zakonyprolidi.cz 406/2000](https://www.zakonyprolidi.cz/cs/2000-406). The scale's worst class is G ("G - Mimořádně nehospodárná" in the Sreality codelist; classes per vyhláška 264/2020 Sb.) — [Sreality import spec v3.0.0, tab. 1](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- **Penalty:** § 12a odst. 1 písm. n) — an intermediary who "neuvede klasifikační třídu ... v informačních a reklamních materiálech podle § 7a odst. 2 písm. e) nebo § 7a odst. 3 písm. d)" commits an offence; fine up to **200 000 Kč** (§ 12a odst. 4 písm. a)) — [zakonyprolidi.cz 406/2000](https://www.zakonyprolidi.cz/cs/2000-406)
- **Exemptions (Sreality's summary):** the duty does not apply e.g. to recreational buildings and buildings protected under heritage law; refers to § 7 odst. 5 ZHE. Note: Sreality's page mistypes the act as "406/2006 Sb." — [Sreality nápověda PENB](https://o-seznam.cz/napoveda/sreality/uzitecne-informace/prukaz-energeticke-narocnosti-budovy/)
- **4.3 Broker identification, CORRECTED source.** Zákon 39/2020 Sb. contains no provision on advert content; § 3 odst. 2 písm. a) only lists "poskytnutí inzertní služby" as part of brokerage; § 12 sets pre-contract information duties (defects, encumbrances in public registers, commission agreed with third party) — [zakonyprolidi.cz 39/2020 (verze 4, 1. 7. 2021)](https://www.zakonyprolidi.cz/cs/2020-39). The "who and IČO" requirement comes from the MMR recommendation: an advert must make clear who holds the brokerage authorisation; "Uvedení IČ by mělo být jednoznačné hned u názvu osoby, nebo snadno a neprodleně zjistitelné, např. na jedno přesměrování (jeden klik)"; IČ is always 8 digits; examples "Jan Novák IČ", "Petr Novák, Nejlepší byty, s.r.o., IČ", franchise "Jiří Rychlý Metelka, IČ, Nejlepší byty, s.r.o., IČ" — [MMR, Doporučení prověrky jednoznačnosti inzerce](https://mmr.cz/getmedia/8289e5c4-8083-46e9-abcf-8ff447bf3db7/Doporuceni-k-provereni-inzertnich-forem-nabidky-nemovitosti-a-propagace-sluzeb-realitniho-zprostredkovatele.pdf.aspx?ext=.pdf). This is a recommendation (non-binding), grounded in consumer-protection law (misleading practice).
- **4.2 "cena + provize / info v RK", CORRECTED.** Sreality rule 106: advertisers must state "finální cenu nemovitosti, včetně všech poplatků, zákonné sazby DPH, provize" — [Sreality Pravidla inzerce](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/). RealityMix 6f: "konečné ceny nemovitosti s DPH a provizí za zprostředkování"; 6j: listings with "spekulativní či nulovou cenu" may be deleted — [RealityMix Smluvní podmínky inzerce 2023](https://realitymix.cz/bundles/rmixfront/files/Smluvni_podminky_inzerce_2023.pdf). So the skill should output one all-in price; "+ provize" is non-compliant on these portals.
- **4.2 Vlastnictví, CORRECTED.** Sreality `ownership` codelist = 1 Osobní, 2 Družstevní, 3 Státní/obecní (required for Byty). A co-ownership share is a separate listing function `advert_function` = 4 "Podíly" with `share_numerator`/`share_denominator` (required) — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- **4.2 Plochy, CONFIRMED (do not add up).** Sreality rule 104i defines "Celková plocha" (includes rooms, balkon, terasa, garáž, sklepy) vs "Užitná plocha" (rooms inside external walls, without balkon, lodžie, terasa and příslušenství); for houses state užitná plocha and plocha pozemku separately — [Sreality Pravidla inzerce](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)
- **4.2 Portal limits, ANSWERED for Sreality only:** `description` max 3 000 characters with "nevhodná slova" detection (also `description_en`, `description_ru`) — [Sreality import spec, § 2.2.1](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf). No title field exists in the import attribute table (see next section).
- **4.5 Cookies/GDPR, CONFIRMED and sharpened:** non-technical cookies need prior opt-in consent under § 89 odst. 3 zákona 127/2005 Sb. (after novela 374/2021 Sb.); only technical cookies are exempt — [ÚOOÚ seminar 2024, Praxe ÚOOÚ v oblasti cookies](https://uoou.gov.cz/media/seminare-uoou/prezentace/2024-06-12-p04-praxe-uoou-v-oblasti-cookies.pdf)
- **4.5 Maps:** Sreality validates addresses against Mapy.cz and accepts a `mapy_panorama_url` — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf) (supports the audit's "Mapy.cz is the familiar one").

### Inferences
- The skill's PENB question should have three outcomes: class known (A–G + optional kWh/m²·rok), PENB missing/not handed over → print "G" (worst class), or exempt building → say why. Printing "PENB: G (průkaz nebyl dodán)" is the safe default for brokers.
- Broker block on every piece: "Jméno Příjmení, [Firma s.r.o.,] IČ 12345678" plus phone/e-mail.

### Gaps
- Exact current wording of § 7 odst. 5 ZHE exemptions was not read.
- No ČOI decision specifically on "info v RK" / "cena na vyžádání" was found (searched coi.gov.cz results; none matched).

## Sreality.cz (Seznam): fields, enumerations, limits, photo and content rules, import

### Takeaway
Sreality's import spec (XML-RPC, v3.0.0, PDF dated 2024/10) is public and gives the authoritative field names and codelists; the "Pravidla inzerce" page gives the content rules (one property per ad, contacts only in the contact field, no URLs/CAPS/superlatives, all-in price, ≥3 photos with interior + exterior). Description max 3 000 chars; there is no title field to write.

### Cited Findings
**Import interface**
- XML-RPC at `https://import.sreality.cz/RPC2`, UTF-8; test account (3 months, free) via info@sreality.cz; all parameters must be passed, optional ones as empty values of the right type — [Sreality import spec v3.0.0](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf). Help-index page for import: [Importní rozhraní](https://o-seznam.cz/napoveda/sreality/pro-realitni-kancelare/importni-rozhrani/)
- Methods include addAdvert, delAdvert, addPhoto, delPhoto, addVideo (up to 10 videos, max 3 GB each), seller (makléř) management, listInquiry/getInquiry — same source.

**Always-required fields (addAdvert)** — same source, tab. 1:
- `advert_function`: 1 Prodej, 2 Pronájem, 3 Dražby, 4 Podíly
- `advert_lifetime`: 1=7 dní, 2=14, 3=30, 8=45, 4=90, 6=180, 7=360
- `advert_price` (double), `advert_price_currency`: 1 Kč, 2 USD, 3 EUR
- `advert_price_unit`: 1 za nemovitost, 2 za měsíc, 3 za m2, 4 za m2/měsíc, 5 za m2/rok, 6 za rok, 7 za den, 8 za hodinu, 9 za m2/den, 10 za m2/hodinu
- `advert_type`: 1 Byty, 2 Domy, 3 Pozemky, 4 Komerční, 5 Ostatní
- `description` (string), `locality_city`, `locality_inaccuracy_level` (1 exact, 2 street/obec, 3 část města)

**Conditionally required**
- `advert_subtype` (one per category). Byty: 2 1+kk, 3 1+1, 4 2+kk, 5 2+1, 6 3+kk, 7 3+1, 8 4+kk, 9 4+1, 10 5+kk, 11 5+1, 12 6 a více, 16 Atypický, 47 Pokoj. Domy: 37 Rodinný, 39 Vila, 40 Na klíč, 33 Chata, 43 Chalupa, 44 Zemědělská usedlost, 35 Památka/jiné, 54 Vícegenerační dům. Pozemky: 19 Bydlení, 18 Komerční, 20 Pole, 21 Lesy, 22 Louky, 23 Zahrady, 46 Rybníky, 48 Sady/vinice, 24 Ostatní. Komerční: 25 Kanceláře, 26 Sklady, 27 Výroba, 28 Obchodní prostory, 29 Ubytování, 30 Restaurace, 31 Zemědělský, 38 Činžovní dům, 49 Virtuální kancelář, 56 Ordinace, 57 Apartmány, 32 Ostatní. Ostatní: 34 Garáž, 52 Garážové stání, 50 Vinný sklep, 51 Půdní prostor, 53 Mobilheim, 36 Ostatní — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- `advert_room_count` (required for Domy): 1–4 pokoje, 5 = 5 a více, 6 = Atypický
- Byty require: `balcony`, `loggia`, `terrace`, `cellar` (bool), `floor_number` (int), `ownership` (1 Osobní, 2 Družstevní, 3 Státní/obecní), `garage`, `parking_lots` (bool), `building_condition`, `building_type`, `usable_area`
- Domy require: `estate_area`, `usable_area`, `basin`, `cellar`, `garage`, `parking_lots`, `object_type` (1 Přízemní, 2 Patrový), `building_condition`, `building_type`, `advert_room_count`
- Pozemky require `estate_area`; Pronájem requires `ready_date` (datum nastěhování); Podíly require `share_numerator`, `share_denominator`
- `building_condition` (Stav objektu): 1 Velmi dobrý, 2 Dobrý, 3 Špatný, 4 Ve výstavbě, 5 Projekt, 6 Novostavba, 7 K demolici, 8 Před rekonstrukcí, 9 Po rekonstrukci, 10 V rekonstrukci
- `building_type` (Stavba): 1 Dřevostavba, 2 Cihlová, 3 Kamenná, 4 Montovaná, 5 Panelová, 6 Skeletová, 7 Smíšená, 8 Modulární

**Optional fields worth asking for** (same source)
- Areas (int m²): `floor_area` (label changed from "Plocha podlahová" to "Celková plocha"), `building_area` (zastavěná), `balcony_area`, `loggia_area`, `terrace_area`, `cellar_area`, `garden_area`, `nolive_total_area`, `basin_area`, office/shop/store/production areas
- Price: `advert_price_negotiation` (Cena k jednání, bool), `advert_price_text_note` (Poznámka k ceně; also _en/_ru), `commission` (Provize — reintroduced **only for pronájmy**), `tenant_not_pay_commission` (bool), `refundable_deposit` (vratná kauce), `cost_of_living` (string, Náklady na bydlení), `annuity`, `mortgage`/`mortgage_percent`
- Energy: `energy_efficiency_rating` 1 A Mimořádně úsporná, 2 B Velmi úsporná, 3 C Úsporná, 4 D Méně úsporná, 5 E Nehospodárná, 6 F Velmi nehospodárná, 7 G Mimořádně nehospodárná; `energy_performance_certificate` (1 vyhl. 148/2007, 2 vyhl. 78/2013, 3 vyhl. 264/2020); `energy_performance_summary` (kWh/m²·rok); `energy_performance_attachment` (PDF/JPG); `advert_low_energy`
- Building/unit: `elevator` (1 Ano, 2 Ne), `easy_access` (bezbariérový), `floors` (počet podlaží), `underground_floors`, `flat_class` (1 Mezonet, 2 Loft, 3 Podkrovní, 4 Jednopodlažní), `furnished` (1 Ano, 2 Ne, 3 Částečně), `object_age` (rok výstavby), `reconstruction_year`, `acceptance_year` (kolaudace), `ceiling_height`, `apartment_number`, `personal` (Převod do OV: 1 Ano, 2 Ne), `exclusively_at_rk` (exkluzivní zastoupení), `extra_info` (1 Rezervováno, 2 Prodáno)
- House: `object_kind` (1 Řadový, 2 Rohový, 3 V bloku, 4 Samostatný), `object_location` (1 Centrum obce, 2 Klidná část obce, 3 Rušná část obce, 4 Okraj obce, 5 Sídliště, 6 Polosamota, 7 Samota), `surroundings_type` (1 Bydlení, 2 Bydlení a kanceláře, 3 Obchodní, 4 Administrativní, 5 Průmyslová, 6 Venkovská, 7 Rekreační, 8 Rekreačně nevyužitá), `protection` (Ochranné pásmo, Národní park, CHKO, Památková zóna, Památková rezervace, Kulturní památka, Národní kulturní památka)
- Utilities: `water`, `gully` (Veřejná kanalizace, ČOV pro celý objekt, Septik, Jímka, Trativod), `gas`, `electricity` (120V/230V/400V/Bez přípojky), `heating_source` (e.g. Plynový kondenzační kotel, Tepelné čerpadlo, Ústřední dálkové…), `heating_element` (Radiátory, Podlahové vytápění, Přímotop, Krb…), `water_heat_source`, `circuit_breaker`, `phase_distributions`, `ftv_panels`, `solar_panels`, internet type/speed/provider, `road_type`, `transport` multiselect (1 Vlak, 2 Dálnice, 3 Silnice, 4 MHD, 5 Autobus), `parking` (počet míst), `garage_count`
- Media/links: `matterport_url`, `mapy_panorama_url`, `keywords`
- Location: city/street/č.p./č.o. validated against Mapy.cz; or RUIAN/UIR code; or GPS; flats should be specified down to č.p./č.o. — [Sreality import spec § 1.7](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)

**Text limits**
- `description`, `description_en`, `description_ru`: max **3 000 characters**, inappropriate-word detection, error 455 on failure — [Sreality import spec § 2.2.1](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- Language: primarily Czech with diacritics; EN and RU accepted (rules 94–95) — [Sreality Pravidla inzerce](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)

**Photo requirements (three Seznam sources disagree on size)**
- Import spec: min 480×360 px, max file 100 MB, **minimum 3 photos to publish**, max 100; JPEG/GIF/PNG; duplicate photos rejected (451); `photo_kind` photo / photo_360 / floor_plan; `room_type` codelist 1–32 (Obývací pokoj … 22 2D půdorys, 23 3D půdorys, 25 Energetický štítek, 26 Umístění na mapě…); publish_status 29 "Inzerát nemá dostatek fotek (minimum 3)" — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- Pravidla inzerce 111–119: ≥3 different photos; first photo only of the offered property; at least one interior and one exterior; no collage at position 1; floor plans and maps from position 2; **PENB label photo from position 3**; no standalone agency logo; no printscreens; params "min. 480 × 360 px, max. 1920 × 1080 px, poměr stran 4:3, max. 5 MB, JPG"; logo only as transparent watermark ≤150×70 px, 10 px from bottom-right, 30 % opacity; no text captions, contacts, web addresses, people or ads in photos; no readable licence plates; no documents except plans/maps; correct orientation; virtual tour only via the designated field (Matterport) — [Sreality Pravidla inzerce](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)
- Technical-parameters page says max **10 MB**, JPG only, 4:3 landscape; up to 10 videos ≤3 GB; virtual tour = Matterport link only — [Sreality Technické parametry](https://o-seznam.cz/napoveda/sreality/uzitecne-informace/technicke-parametry-fotografie-videoprohlidky-virtualni-prohlidky/). Conflicts with 5 MB (rules) and 100 MB (import); the strictest is 5 MB, 1920×1080, 4:3 JPG.

**Content rules (Pravidla inzerce, numbered as on the page)** — [Sreality Pravidla inzerce](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)
- 93 only real, true information; 96 correct category/subcategory; 97 update within 24 h when status/data change
- 99 contact details only in the "Kontakt" field, with name and contact of a specific broker (natural person)
- 103 one property per listing; 105 no house-build offers without a specific plot
- 104a no CAPS text (except official names/abbreviations); 104b no links to competing real-estate services; 104c no broker portraits; 104d no URLs/domains (except a specific e-auction); 104e no superlatives or unverifiable quality claims; 104f no commercial messages/ads/mentions of competitors; 104g no short-term rental (<1 month); 104h no exchange offers or "přihlášení k trvalému pobytu"
- 106 final price incl. all fees, DPH, provize; price must include anything without which the property cannot be acquired (e.g. sklep, terasa); 107 družstevní byty: price = sum of all related payments, plus whether převod do OV is possible; 108 no duplicate offers with different/speculative price or small variations
- 109–110 no copied/unlicensed photos, no photos of third-party property; 121 video tour without advertising
- Broker records: each listing must be assigned to a makléř; a non-employee makléř must have IČO (`client_ic`, `client_is_employee`) — [Sreality: Podmínky pro založení inzerátu](https://o-seznam.cz/napoveda/sreality/pro-realitni-kancelare/podminky-pro-zalozeni-a-zverejneni-inzeratu/); [import spec § 2.5](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- Terms of service (registered users, effective 14. 8. 2026): [SP Sreality](https://o-seznam.cz/napoveda/sreality/smluvni-podminky-sluzby-sreality-cz/vkladani-inzerce-do-databaze-serveru-ucinne-od-14-8-2026/) (index only; not read in full)

### Inferences
- No `title`/`name` attribute exists in the addAdvert table, so the visible headline (e.g. "Prodej bytu 2+kk 54 m²") is generated by Sreality from category, subtype, area and locality. The skill should not promise a Sreality title; it should get the structured fields right. (Inference from the attribute list; UNVERIFIED on a live page.)
- Target ≤ 3 000 characters including spaces for the Czech popis; keep a shorter variant (~1 500) for portals with unknown limits.
- Since `commission` exists only for rentals, sale prices must already include provize.

### Gaps
- Sreality title display format and any perex/short-text field: not verified on a live listing (Sreality's public JSON endpoint did not return JSON to curl).
- Whether `floor_number` counts přízemí as 0 or 1: not stated in the spec.
- Full terms of service 14. 8. 2026 not read.

## Bezrealitky.cz, iDNES Reality, RealityMix, Reality.cz

### Takeaway
Bezrealitky is owner-only for rentals and non-commercial by design (brokers banned from rental ads, 35 000 Kč penalty), requires ≥5 photos without watermarks, and forbids direct contacts in the ad. iDNES Reality and RealityMix accept agency exports; their public terms give content rules but no public import/field spec was found. RealityMix's rules are the most detailed on style.

### Cited Findings
- **Bezrealitky:** an Inzerát must contain "alespoň 5 fotografií Nemovitosti (fotografie Nemovitosti nesmí obsahovat reklamu, vodoznak apod.)"; minimum advertising period 1 calendar month; "Realitní makléř není oprávněn provést Objednávku inzerce ... za účelem inzerce nabídky pronájmu" — smluvní pokuta 35 000 Kč per breach and deletion (čl. 3.1); property managers may not advertise sales (čl. 3.2); only true, non-misleading data and no direct contact details (phone, e-mail) that bypass Bezrealitky's messaging (čl. 3.5); URL redirects to competing portals forbidden (čl. 3.7); the server is for non-commercial ads, developer projects only with written consent, 35 000 Kč penalty (čl. 3.10) — [Bezrealitky Obchodní podmínky služby Inzerce (PDF)](https://api.bezrealitky.cz/page-file/62-smluvni-podminky-sluzby-inzerce-nove-1745494027.pdf), linked from [bezrealitky.cz/informace/smluvni-podminky](https://www.bezrealitky.cz/informace/smluvni-podminky)
- Bezrealitky's "Garance vrácení ceny" requires no direct contact in the ad and no major defects ("chybějící fotografie, chybějící popis Nemovitosti, neúplné či nesmyslné údaje o ceně") — same PDF.
- **iDNES Reality (MAFRA):** listings entered via online form or "hromadným exportem dat"; advertiser responsible for "bezchybných, pravdivých a úplných dat"; delete-and-reupload to jump the list is forbidden; "Zadavatel není oprávněn uvádět do fotografií v inzerátu žádné textové či jiné informace s výjimkou vodoznaku" — [iDNES Reality VOP platné od 1. 2. 2026](https://reality.idnes.cz/pdf/vop_reality_idnes_cz_2026-02-01.pdf) (index: [reality.idnes.cz/podminky](https://reality.idnes.cz/podminky))
- iDNES listing detail labels seen on a live agency listing: Číslo zakázky, Cena ("4 379 000 Kč"), Konstrukce budovy (panelová), Stav bytu (velmi dobrý stav), Vlastnictví (osobní), Přístupová komunikace, Lokalita objektu, Výstavba (1968), Užitná plocha (49 m²), **Podlaží "1. patro (2. NP)"**, Počet podlaží budovy, Balkon (3 m²), Vybavení (částečně zařízený), **PENB "G (vyhl. č. 264/2020 Sb.)"**; title "Prodej Bytu 3+1 s balkonem, Šumperk, ul. Vrchlického"; contact block = broker name, e-mail, phone, company, address — [iDNES listing example](https://reality.idnes.cz/detail/prodej/byt/sumperk-vrchlickeho/6b06f69399dbdcbb740ce8a1/)
- iDNES Reality claims ~1 000 000 users/month (NetMonitor) — [reality.idnes.cz/inzerujte](https://reality.idnes.cz/inzerujte)
- **RealityMix (DALTEN media), terms effective 1. 10. 2023, čl. 6 Pravidla inzerce:** Czech with diacritics; no links to competing portals; correct category; no contact info on persons/firms/websites outside designated fields; true info "včetně konečné ceny nemovitosti s DPH a provizí za zprostředkování"; only photos of the property without advertising or graphic highlighting; no identical offers / small variations / speculative price. Text bans: words in CAPS, more than one "!", **question, exclamation and imperative sentences**, repeated words, excessive punctuation ("…"), smileys, HTML tags, ending lists with "atd."/"a tak dále"/"…", superlatives ("nejlepší služby…"), empty phrases ("vše, co jste kdy chtěli vědět o…", "přijďte se podívat…"), logos in photo slots, ads/competitor mentions, copied photos. Deletion for speculative/zero price, duplicates, unrealistic values — [RealityMix Smluvní podmínky inzerce 2023](https://realitymix.cz/bundles/rmixfront/files/Smluvni_podminky_inzerce_2023.pdf)
- RealityMix accepts listings online or through "podporované exportní programy"; related products IREST and RMIX MLS — [realitymix.cz/o-nas](https://realitymix.cz/o-nas.php)

### Inferences
- A broker-facing skill should not target Bezrealitky for rentals at all and should treat it as owner-only in practice.
- The RealityMix style bans make a good portable "house style" for all portals: no CAPS, no "!", no questions or imperatives in the popis, no "atd.", no superlatives.

### Gaps
- No public import/field spec found for iDNES Reality, RealityMix or Bezrealitky; agencies use CRM exports. Field names/codelists for these portals are UNVERIFIED.
- Reality.cz: homepage reachable, but its terms and import rules were not found.
- Text length limits for Bezrealitky, iDNES and RealityMix: not found (UNVERIFIED).

## Czech listing terminology and popis conventions

### Takeaway
Use the Sreality codelist as the canonical vocabulary: dispozice "N+kk"/"N+1", "6 a více", "Atypický", "Pokoj"; stav objektu (10 values); konstrukce (8 values). State areas by type (užitná vs celková; balkon/lodžie/terasa/sklep separately), floors as "N. patro (N+1. NP)", ownership as osobní/družstevní, and one all-in price.

### Cited Findings
- Dispozice and subtype enums as listed above — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- Obytná místnost (old building decree 268/2009 Sb.): min 8 m²; a one-room flat min 16 m²; kitchen counts as obytná místnost only if ≥12 m² with direct daylight/ventilation; decree repealed 1. 1. 2024 (by 283/2021 Sb.) — via [epravo.cz 268/2009](https://www.epravo.cz/top/zakony/sbirka-zakonu/sb/2009/268) (secondary summary, current replacement decree not read: UNVERIFIED for 2026)
- Podlahová plocha bytu per NV 366/2013 § 3 (MMR letter 9. 12. 2025): measured to the inner face of walls including partitions, columns, chimneys and areas under built-in furniture, baths, showers; **excludes balkony, lodžie, terasy and sklepní kóje** in common parts — [MMR-79198/2025-31](https://mmr.gov.cz/getmedia/0f223fee-dc3c-4b93-a246-95ec2fdf6e00/MMR-79198-2025-31-ze-dne-9-12-2025-(Vypocet-podlahove-plochy)_1.pdf.aspx?ext=.pdf) (the letter itself mistypes "366/2014")
- Developers often state two figures because the NV 366/2013 number (with partitions) differs from the classic room-sum figure — [e15.cz](https://www.e15.cz/byznys/reality-a-stavebnictvi/polovina-nabizenych-bytu-v-praze-uvadi-spatne-plochu-1206874) (secondary)
- Sreality's own definitions: Celková plocha (incl. balkon, terasa, garáž, sklepy) vs Užitná plocha (rooms only) — rule 104i, [Sreality Pravidla inzerce](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)
- Floor notation in practice: "1. patro (2. NP)" — [iDNES listing](https://reality.idnes.cz/detail/prodej/byt/sumperk-vrchlickeho/6b06f69399dbdcbb740ce8a1/)
- Družstevní byt: price = sum of all payments (incl. členský podíl / remaining loan share), and say whether převod do OV is possible (field `personal`) — rule 107 + import spec
- "Cena k jednání" is a boolean (`advert_price_negotiation`), with free-text "Poznámka k ceně" (`advert_price_text_note`) for things like "včetně provize a právního servisu", "+ poplatky za služby" — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- Monthly costs go in `cost_of_living` ("Náklady na bydlení", free text) — same source
- Status labels "Rezervováno"/"Prodáno" are a field (`extra_info`), not description text — same source
- Style bans (CAPS, superlatives, URLs, ads, "!", questions/imperatives, "atd.", "přijďte se podívat") — [Sreality Pravidla](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/); [RealityMix podmínky](https://realitymix.cz/bundles/rmixfront/files/Smluvni_podminky_inzerce_2023.pdf). Real listings still use clichés such as "neváhejte nás kontaktovat" and "tou pravou volbou" — [iDNES listing](https://reality.idnes.cz/detail/prodej/byt/sumperk-vrchlickeho/6b06f69399dbdcbb740ce8a1/)

### Inferences
- Suggested popis skeleton (≤3 000 chars): 1) perex 1–2 sentences: type, dispozice, area, location, the one strongest fact; 2) Dispozice a vybavení (room by room, which room faces where); 3) Dům a technický stav (konstrukce, stav, rok rekonstrukce, výtah, PENB class); 4) Náklady a vlastnictví (OV/DV, fond oprav / zálohy, převod do OV); 5) Parkování a příslušenství (sklep, balkon m², garážové stání); 6) Lokalita a doprava (MHD stop + minutes, škola, obchod); 7) closing factual line (termín uvolnění), no imperative call to action (RealityMix bans imperatives). Formal Czech, vykání if addressing the reader at all.
- Clichés to avoid (inferred from bans + examples): "jedinečná příležitost", "nejlepší", "neváhejte", "přijďte se podívat", "atd.", exclamation marks, CAPS headings.

### Gaps
- Portal SEO guidance for descriptions: none found on Sreality/iDNES/RealityMix help pages.
- Current decree replacing 268/2009 (definition of obytná místnost after 1. 1. 2024, and under the new building act) not read.
- No authoritative source found defining "+kk" (kuchyňský kout) — convention only (UNVERIFIED but universal).

## Mandatory advert content: PENB, broker identification, price

### Takeaway
Every advert (portal, leták, exposé, social post, property site) must show the PENB class (or G if no průkaz was handed over), a clear identification of the broker with IČO reachable in one click, and one final price including DPH, fees and provize.

### Cited Findings
- PENB class in all "informačních a reklamních materiálech"; worst class if no graphic part; fine up to 200 000 Kč for intermediaries — [zákon 406/2000 § 7a, § 12a](https://www.zakonyprolidi.cz/cs/2000-406)
- Sreality shows class (per 264/2020), the kWh/m²·rok indicator, and the průkaz as PDF/JPG — [Sreality nápověda PENB](https://o-seznam.cz/napoveda/sreality/uzitecne-informace/prukaz-energeticke-narocnosti-budovy/)
- Broker identification with IČO, one click away; franchise/agent chains named explicitly — [MMR doporučení](https://mmr.cz/getmedia/8289e5c4-8083-46e9-abcf-8ff447bf3db7/Doporuceni-k-provereni-inzertnich-forem-nabidky-nemovitosti-a-propagace-sluzeb-realitniho-zprostredkovatele.pdf.aspx?ext=.pdf)
- Consumer-protection price rule: price "včetně daní, poplatků a jiných obdobných peněžitých plnění" (zákon 634/1992 § 5a odst. 3 písm. c), version 57, valid to 31. 12. 2026) — [zakonyprolidi.cz 634/1992](https://www.zakonyprolidi.cz/cs/1992-634)
- Portal price rules: Sreality 106–107, RealityMix 6f/6j (above).

### Inferences
- "Cena v RK"/"info v RK" is incompatible with Sreality rule 106 and RealityMix 6j as written; the skill should refuse to produce it and ask for a price.

### Gaps
- No ČOI statement on "cena na vyžádání" for real estate was found.

## Marketing materials (leták, exposé, social)

### Takeaway
Legal hooks are thin but clear: PENB class and broker ID on every piece; unaddressed letáky must not be put in boxes marked "nevhazujte reklamu" (zákon 40/1995 § 2 odst. 1 písm. c)). Print: A4 210×297, A5 148×210 mm, 3 mm bleed is the common default (confirm with the printer). Little primary evidence was found on agency exposé contents or Czech social-media practice.

### Cited Findings
- Zákon 40/1995 § 2 odst. 1 písm. c) bans "šíření nevyžádané reklamy v listinné podobě, pokud adresáta obtěžuje; za reklamu, která obtěžuje, se považuje reklama směřující ke konkrétnímu adresátovi za podmínky, že adresát dal předem jasně a srozumitelně najevo, že si nepřeje..."; current version 10. 10. 2025 (verze 39) — [zakonyprolidi.cz 40/1995](https://www.zakonyprolidi.cz/cs/1995-40)
- A sticker on the mailbox is treated as that prior refusal; complaints go to the krajský živnostenský úřad — [dauc.cz](https://www.dauc.cz/clanky/295/reklamni-cinnost-a-zivnostenske-podnikani-v-dotazech); [finance.cz](https://www.finance.cz/clanky/57077-chrante-se-pred-obtezujici-reklamou/) (secondary)
- A5 = 148×210 mm; with 3 mm bleed the file is 154×216 mm — [lasertryk.dk PDF guide](https://lasertryk.dk/content/dat/download/PDF-guide-EN-NEUTRAL.pdf); bleed varies by printer (2.5 mm SK, 1.5 mm PL); safe zone ≥3 mm from trim; CMYK, 300 DPI PDF — [exprestlac.sk](https://www.exprestlac.sk/s_images/exprestlac/media/how_to_prepare_a_document_for_printing_sk.pdf?5) (no Czech printer spec read: UNVERIFIED for CZ)
- MMR says the broker-identification principle also covers social networks and the broker's own web — [MMR doporučení](https://mmr.cz/getmedia/8289e5c4-8083-46e9-abcf-8ff447bf3db7/Doporuceni-k-provereni-inzertnich-forem-nabidky-nemovitosti-a-propagace-sluzeb-realitniho-zprostredkovatele.pdf.aspx?ext=.pdf)
- Facebook Marketplace launched in CZ in 2017; a Czech property manager's notes say it posts on Marketplace and in property groups but warns of low-quality leads — [cc.cz 2017](https://cc.cz/2017/08/facebook-spustil-v-cesku-marketplace-vlastni-trziste-na-prodej-mezi-uzivateli/); [coda.io notes](https://coda.io/@tomas-kucera/spravujeme-cz/inzerce-nemovitosti-22) (secondary, dated)
- Sreality rule 104c bans broker portraits in listings and 121 bans ads in video tours — so portal assets and social assets must be separate exports — [Sreality Pravidla](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)

### Inferences
- Every print/social template should have fixed slots: PENB class badge, price "X Kč" (all-in), broker name + firma + IČ, QR to the property site.
- A "Prodáno" post must not reveal the sale price or buyer data without consent (GDPR; inference).

### Gaps
- Exposé/prodejní brožura contents of RE/MAX, M&M, Century 21: not researched (no primary pages read).
- Current Facebook Marketplace property rules in CZ, Instagram/Reels practice, cover-photo conventions: no reliable source found.

## Property microsite (web nemovitosti)

### Takeaway
No Czech primary source describes a standard "web nemovitosti". What is verifiable: the same PENB, broker-ID and price rules apply on the broker's own web; Matterport is the de-facto tour format (Sreality accepts only Matterport links); non-technical cookies require opt-in; contact forms collect personal data under GDPR.

### Cited Findings
- MMR: brokers' own websites fall under the same identification expectations, including "o nás" disclosure of franchise/trade names — [MMR doporučení](https://mmr.cz/getmedia/8289e5c4-8083-46e9-abcf-8ff447bf3db7/Doporuceni-k-provereni-inzertnich-forem-nabidky-nemovitosti-a-propagace-sluzeb-realitniho-zprostredkovatele.pdf.aspx?ext=.pdf)
- Virtual tour: Matterport link only on Sreality; separate field, not in the description — [Sreality Technické parametry](https://o-seznam.cz/napoveda/sreality/uzitecne-informace/technicke-parametry-fotografie-videoprohlidky-virtualni-prohlidky/); rule 116 [Sreality Pravidla](https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/)
- Typical portal media types to mirror: photos, 360° photos, 2D/3D půdorys, PENB label, map, up to 10 videos — [Sreality import spec](https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf)
- Cookies: opt-in for non-technical cookies under § 89 odst. 3 ZEK — [ÚOOÚ 2024](https://uoou.gov.cz/media/seminare-uoou/prezentace/2024-06-12-p04-praxe-uoou-v-oblasti-cookies.pdf)
- Portal contact forms (example) collect jméno, e-mail, telefon, zpráva with a pre-filled Czech message — [iDNES listing](https://reality.idnes.cz/detail/prodej/byt/sumperk-vrchlickeho/6b06f69399dbdcbb740ce8a1/)

### Inferences
- Microsite sections to encode: galerie (first photo = the property), virtuální prohlídka (Matterport), půdorys, klíčové parametry (same fields as Sreality), PENB class + průkaz ke stažení, cena (all-in), lokalita/mapa (Mapy.cz panorama optional), dokumenty, kontaktní formulář with GDPR notice, broker block with IČ, cookie opt-in if any analytics.
- Address precision: offer the same 3 levels as Sreality's `locality_inaccuracy_level` (exact / street / district) for seller privacy.

### Gaps
- No Czech agency microsite examples were reviewed; contents above are inferred from portal fields and law, not observed practice.
