# Czech broker (realitní makléř) workflow and lead handling, Dec 2026

Scope note: research done 2026-12-10 with about 17 web searches/fetches. Several key questions (exact portal enquiry
e-mail formats, response-time norms, follow-up cadence, number of viewings per sale) have **no reliable public source**
in what I found; they are marked UNVERIFIED or listed under Gaps. Agency/portal marketing claims are labelled as such.
Statute citations come from secondary sources (law-firm and news articles), not the Sbírka zákonů text.

## 0. Audit section 4.6 (`follow-up-with-leads`): claims checked

### Takeaway
4.6 is broadly right. WhatsApp as a source is well supported (89 % of Czech internet users, 2026). Seznam e-mail is
reachable over IMAP. "Very common" holds, but the only market-share number is from 2009. Corrections: add Facebook
Messenger as a channel (78 %), and note that many agency brokers already get portal leads inside agency software.

### Cited Findings
- WhatsApp is used by 89 % of Czech internet users, Facebook Messenger 78 %, Instagram Direct 31 %, iMessage 13 %,
  Telegram 11 % (ESET + Ipsos survey, March 2026; article dated 19 Jul 2026; sample size and method not published;
  Viber/Signal/SMS not reported) — [arecenze.cz](https://www.arecenze.cz/clanky/cesi-si-mysli-ze-whatsapp-je-bezpecny-nukib-ohlasil-opak-problem-je-i-telegram/)
- An older Czech survey had Messenger 76 % and WhatsApp 41 % (undated). It conflicts with the 2026 figure and is
  outdated — [novinky.cz](https://www.novinky.cz/clanek/internet-a-pc-software-whatsapp-i-facebook-messenger-internetove-komunikatory-pouziva-vetsina-cechu-40485066)
- ČSÚ: 56 % of people in CZ used internet-app calls (Skype, WhatsApp, …) in 2022 — [ČSÚ PDF](https://www.czso.cz/documents/10180/164606768/0620042205.pdf)
- Seznam's mailboxes received about 28 bn e-mails in 2024 (about 76.2 M/day, +1.3 % y/y) — [MediaGuru 2025/06](https://www.mediaguru.cz/clanky/2025/06/seznam-cz-a-ecomail-podil-spamu-loni-mirne-poklesl/)
- The only freemail share figure found is from 2009 (Miton, >278k users): Seznam.cz + Email.cz 55.65 %, Centrum/Atlas 12.97 % — [Lupa.cz](https://www.lupa.cz/clanky/jake-jsou-podily-ceskych-freemailu/)
- Seznam once reported 6.5 M mailboxes (article undated) — [Lupa.cz](https://www.lupa.cz/clanky/napiste-mi-na-antosseznam-cz/)
- ČSÚ: 85 % of Czechs aged 16–74 used e-mail in 2021 (EU 76 %) — [ČSÚ PDF](https://www.czso.cz/documents/10180/164606768/0620042205.pdf)
- Seznam IMAP: `imap.seznam.cz:993` SSL/TLS, username = full address. SMTP: `smtp.seznam.cz:465`. Same server for
  @email.cz. IMAP must be enabled in the mailbox settings first. All of this comes from **third-party** guides, not
  napoveda.seznam.cz — [Mailbird](https://www.getmailbird.com/setup/access-seznam-cz-via-imap-smtp); [svetandroida.cz](https://www.svetandroida.cz/seznam-cz-android/); [BlueMail email.cz](https://bluemail.me/setup/email-cz-email-account-settings/)
- Accounts with two-step verification need an app-specific password for mail clients. This comes from a user forum
  post (UNVERIFIED) — [Samsung community](https://eu.community.samsung.com/t5/ostatn%C3%AD-galaxy-s-series/nastaven%C3%AD-e-mailu-od-seznamu/m-p/981189/highlight/true)
- Agency software (Realman "Quantum reality") collects "všechny příchozí poptávky … z těchto inzertních serverů". So
  agency brokers often already see portal leads in agency software, not only in their inbox — [Realman/Seznam PDF](https://blog.seznam.cz/wp-content/uploads/2021/11/quantum-cs.pdf)

### Inferences
- Keep WhatsApp + e-mail as the core sources. Add **Facebook Messenger** to the roadmap: it is the second-largest
  messenger in CZ and is used with Facebook-group and Marketplace leads (see §1).
- "Seznam e-mail is very common" is likely still true, but say "no current market-share data". Do not quote 55 %.
- IMAP access for Seznam is plausible. Before building, verify on Seznam's own help pages: the IMAP switch and app
  passwords.
- The no-CRM skill fits **independent brokers and small offices**. Brokers in franchise networks (RE/MAX, Century 21,
  M&M) and agencies on Realman-type software already get portal leads in that software (UNVERIFIED how universal this is).

### Gaps
- No current (2024–2026) Seznam/Email.cz share of Czech mailboxes. No Viber share in CZ.
- No source on how much brokers use WhatsApp vs SMS vs phone with clients specifically. All usage data is for the
  general population.
- I did not verify the WhatsApp chat export or desktop control. Seznam forwarding rules and export features were not
  researched.

## 1. Nábor zakázek (winning listings) and seller documents

### Takeaway
Sources confirm two ways brokers win listings. They phone owners who advertise "bez RK" (often via monitoring tools
and Facebook groups), and they make pitches built on price or "we have a buyer" claims, which consumer sources flag as
tricks. The core seller documents are LV, nabývací titul, PENB and, for flats, the SVJ/družstvo documents. Checks run
through katastr, the insolvenční rejstřík and the Centrální evidence exekucí.

### Cited Findings
- A broker job ad describes the work as actively searching for owners who sell without an agency, working with
  tools such as **OctopusPro**, and monitoring listings and **Facebook groups** — [jobs.cz ad](https://www.jobs.cz/rpd/2001298986/?rps=233)
  (job ad, not a study)
- Another ad says most brokers spend a lot of time calling owners and sourcing listings. Some firms instead hand out
  leads and a database (marketing claim) — [jobs.cz ad](https://www.jobs.cz/rpd/2001269559/)
- Owners who advertise privately get "desítky" calls and e-mails from brokers within hours. Some brokers re-post
  owners' listings without their knowledge — [dostupnyadvokat.cz](https://dostupnyadvokat.cz/blog/triky-realitnich-kancelari)
- Known tactic: a broker answers a private ad claiming a cash buyer, to get a brokerage contract signed — [mesec.cz](https://www.mesec.cz/clanky/nejcastejsi-triky-realitnich-kancelari-pri-koupi-nemovitosti-jak-se-jim-branit/); some agencies pose as private buyers — [novinky.cz](https://www.novinky.cz/finance/clanek/nektere-realitky-klamou-prodavajici-vydavaji-se-za-soukrome-zajemce-338972)
- MMR has a guidance document on advertising, including advertising aimed at "náběr či nábor nemovitostí". A deal may
  be shared with another agency, but the client must be told — [MMR PDF](https://mmr.cz/getmedia/8289e5c4-8083-46e9-abcf-8ff447bf3db7/Doporuceni-k-provereni-inzertnich-forem-nabidky-nemovitosti-a-propagace-sluzeb-realitniho-zprostredkovatele.pdf.aspx?ext=.pdf)
- Inflating the asking price to win the listing is named as a common practice. The property then sits unsold and
  buyers push for big discounts — [e15, 19 Feb 2026](https://www.e15.cz/finexpert/bydleni/vybirate-realitniho-maklere-pozor-na-triky-kvuli-kterym-muzete-prijit-o-miliony-1430812)
- Basic documents: list vlastnictví, nabývací titul, stavební dokumentace, PENB. Prohlášení vlastníka can be requested
  from the SVJ or the building manager. The LV is free online via nahlížení do KN, or a paid copy from a katastrální
  úřad or Czech POINT — [ARROWS (law firm)](https://arws.cz/novinky-v-arrows/jak-pripravit-dokumentaci-pro-prodej-nemovitosti)
- PENB is required for essentially all building sales (zák. 406/2000 Sb.). The fine reaches 100,000 Kč for an
  individual and 200,000 Kč for a company — [ARROWS EN](https://arws.cz/en/news-at-arrows/mandatory-documents-for-selling-real-estate-in-the-czech-republic)
- For flats: a confirmation of no debts toward the SVJ, the fond oprav contribution and planned investments (citing
  OZ §1186–1187). Checks: Centrální evidence exekucí, insolvenční rejstřík, property-tax arrears at the finanční úřad —
  [muj-pravnik.cz](https://muj-pravnik.cz/provereni-nemovitosti-pred-koupi/)
- Revize (electrical, gas, chimney) are not mandatory for a sale but show the property's condition — [estav.cz](https://www.estav.cz/cz/13340)
- ARROWS mentions a new SVJ duty from January 2027 (not checked, UNVERIFIED) — [ARROWS](https://arws.cz/novinky-v-arrows/jak-pripravit-dokumentaci-pro-prodej-nemovitosti)

### Inferences
- A "seller intake" skill should produce a checklist: LV, nabývací titul, PENB (or a plan to commission one),
  prohlášení vlastníka, půdorysy, SVJ/družstvo confirmation of no debts plus fond oprav amount, nájemní smlouvy if
  rented. It should also run checks: LV encumbrances (věcná břemena, zástavy, poznámky), ISIR, CEE.
- Lead follow-up should treat **seller-side leads** (owners met through "bez RK" outreach) as their own lead type,
  alongside buyer enquiries.

### Gaps
- No source on how common farming, doporučení or katastr monitoring (watching ownership changes or plomby) is as a
  listing source. No source on the first-meeting format or how long it takes.
- I did not find whether nájemní smlouvy and půdorysy are standard intake items. This is likely but UNVERIFIED.

## 2. Zprostředkovatelská smlouva (smlouva o realitním zprostředkování) and commission

### Takeaway
By law, exclusivity with a consumer is capped at 6 months (zák. 39/2020 Sb. §14). In practice terms are 3–6 months,
sometimes with extensions. Commission is commonly quoted around 3–5 % of the price. Sources say most often the seller
pays. Public data on commission is old or comes from agencies.

### Cited Findings
- Zák. 39/2020 Sb. §14(3): an exclusive contract with a consumer can be agreed for at most 6 months — [banky.cz](https://www.banky.cz/clanky/prekroceni-sesti-mesicu-nerusi-automaticky-narok-na-realitni-provizi/); [hyponamiru.cz](https://www.hyponamiru.cz/slovnik-pojmu/vyhradni-spoluprace-pri-prodeji/)
- Reported usual terms vary: "6 months" in one source, "zpravidla 3–12 months" in another. That second range is older
  or conflicts with the 6-month cap for consumers. One broker's general terms default to 3 months of exclusivity with
  an option to extend — [novinky.cz](https://www.novinky.cz/clanek/finance-financni-poradna-co-vse-zvazit-pred-podpisem-smlouvy-o-exkluzivite-s-realitkou-40267003); [lawinsider VP](https://lawinsider.com/cs/contracts/6SW4odkMZsK)
- The broker may still be owed commission after the contract ends, if there is a provable link between the broker's
  work and the sale — [banky.cz](https://www.banky.cz/clanky/prekroceni-sesti-mesicu-nerusi-automaticky-narok-na-realitni-provizi/)
- A valid contract must be written and name the property, the price, and the commission or how it is set — [dostupnyadvokat.cz](https://dostupnyadvokat.cz/blog/zprostredkovatelska-smlouva)
- Commission levels: about 4 % in CZ vs an EU average of about 3.3 % (Era Europe, via ČT24, date not shown) — [ČT24](https://ct24.ceskatelevize.cz/ekonomika/70002-provize-realitnich-kancelari-jsou-v-cr-vyssi-nez-v-evrope/);
  4–5 % — [finance.cz](https://www.finance.cz/clanky/508377-prodej-domu-realitni-kancelar-provize/);
  2–6 % — [banky.cz](https://www.banky.cz/slovnik/provize/);
  3–5 % excluding DPH — [estav.cz](https://www.estav.cz/cz/8907.vyberte-si-zkuseneho-realitniho-maklere);
  average 5 % (Next Reality study, **2017**) — [e15](https://www.e15.cz/ceny-bytu/realitni-makleri-na-provizich-vydelaji-7-5-miliardy-rocne-vyplyva-ze-studie-1339700)
- Prague: a good broker's commission does not go below 100,000 Kč (Jan Borruta, Férmakléři.cz). The search snippet
  did not show which article this came from; probably finance.cz, not opened (UNVERIFIED attribution) — [finance.cz](https://www.finance.cz/clanky/508377-prodej-domu-realitni-kancelar-provize/)
- Bezrealitky calls 4 % "a relic of the 90s" (competitor marketing) — [CzechCrunch](https://cc.cz/provize-4-je-prezitek-z-90-let-tvrdi-bezrealitky-za-vystaveni-par-fotek-je-hodne-cokoliv-rype-konkurence/)
- Adverts must show the final price including commission and DPH (warning sign if they do not) — [e15 2026](https://www.e15.cz/finexpert/bydleni/vybirate-realitniho-maklere-pozor-na-triky-kvuli-kterym-muzete-prijit-o-miliony-1430812)
- Regulators: ČOI receives "několik desítek podnětů" a year and carries out up to about two dozen inspections. dTest
  had "desítky stížností" last year — [e15 2026](https://www.e15.cz/finexpert/bydleni/vybirate-realitniho-maklere-pozor-na-triky-kvuli-kterym-muzete-prijit-o-miliony-1430812)

### Inferences
- Skills should never state a "standard" commission as fact. Give a range (about 3–5 % + DPH, often with a minimum
  fee) and label it indicative.
- Follow-up drafts aimed at sellers should not promise exclusivity terms beyond 6 months for consumers.

### Gaps
- No recent (2024–2026) survey of commission level or of who pays. "Seller pays" is the common reading but I found no
  hard data (UNVERIFIED). Buyer-paid or split models exist in some agency models (UNVERIFIED).
- No ARK ČR statement on commissions found; arkcr.cz was not fetched.

## 3. Pricing (stanovení ceny)

### Takeaway
The comparison method on asking prices (portals) and on realized prices (kupní smlouvy in the katastr, ČÚZK/ČSÚ data)
is the standard basis. Sources warn that asking and realized prices differ, and that inflated pricing to win listings
is common.

### Cited Findings
- Comparison databases are built from purchase contracts in the katastr, and asking prices differ from realized
  prices (VUT Brno thesis) — [VUT dspace](https://dspace.vut.cz/bitstreams/59e9ee1b-db7e-4631-8339-bb7d0f190f64/download)
- Final sale prices are recorded in the katastr (ČÚZK) — [SOÚ AV study](https://seb.soc.cas.cz/attachments/article/135/studie1_final.pdf)
- ČSÚ methodology averages unit prices of comparable realized sales by region — [ČSÚ](https://csu.gov.cz/produkty-archiv/7009-06-2003___2005-uvod)
- Bank valuations can come in below the agreed price, and contracts should cover that risk — [e15 2026](https://www.e15.cz/finexpert/bydleni/vybirate-realitniho-maklere-pozor-na-triky-kvuli-kterym-muzete-prijit-o-miliony-1430812)

### Inferences
- For pricing and market briefs, see 4.4 in the audit (separate research). Lead follow-up only needs to know that
  price reductions trigger re-contacting earlier enquirers (UNVERIFIED as a documented norm).

### Gaps
- No source on conventions for "cena k jednání", price-reduction steps and timing, or broker use of Deloitte Real
  Index or Cenová mapa.

## 4. Prohlídky (viewings)

### Takeaway
Agencies commonly have buyers sign a viewing agreement or record ("dohoda/záznam o prohlídce"). It is evidence for
commission claims if the buyer later goes around the agency. Court cases show viewings are evidence in commission
disputes. There is no public data on the number of viewings per sale.

### Cited Findings
- A buyer reports signing a "Dohoda o prohlídce nemovitosti" that lets the agency claim commission if the buyer deals
  with the owner directly (forum post, anecdotal) — [poradte.cz](https://www.poradte.cz/domacnost-a-bydleni/30370-dohoda-o-prohlidce-nemovitosti.html)
- Prague City Court cases discuss viewings as evidence (buyers viewed twice, once with their own expert) and whether
  the broker reported each viewing to the owner — [MS Praha 25 Co 454/2024](https://msp.gov.cz/documents/d/mestsky-soud-v-praze/25co_454_2024_24); [MS Praha 25 Co 381/2023](https://msp.gov.cz/documents/d/mestsky-soud-v-praze/25co_381_2023_13)
- Consumer advice: do not sign a reservation contract straight after a viewing; have it sent and checked by a lawyer — [mesec.cz](https://www.mesec.cz/clanky/nejcastejsi-triky-realitnich-kancelari-pri-koupi-nemovitosti-jak-se-jim-branit/)
- RealCity founder: video tours "se příliš neujaly" on portals (older interview) — [Lupa.cz](https://www.lupa.cz/clanky/milan-zavadil-realcity-cz-videoprohlidky-se-na-realitnich-serverech-prilis-neujaly/nazory/vlakno/1/)

### Inferences
- The follow-up skill should treat "viewed, no decision yet" as the main follow-up bucket. A draft after a viewing
  should ask for feedback and next steps, without pressing for an immediate reservation (consumer sources warn
  against that).

### Gaps
- No sourced data on hromadné prohlídky or open days, viewing safety, the usual number of viewings before
  reservation, or timing of post-viewing follow-up. All UNVERIFIED.

## 5. Lead handling (enquiries, channels, tone, qualification)

### Takeaway
I could not verify the format of portal enquiry e-mails (Sreality, Bezrealitky, iDNES). This is the biggest gap for
the skill: get real samples from pilot brokers. Channel data supports e-mail plus WhatsApp plus Messenger. Phone-first
culture and Czech tone norms are well known but I found no source for them in this pass.

### Cited Findings
- Sreality's broker FAQ PDF now redirects to o-seznam.cz/napoveda. Its general contact is info@sreality.cz. No public
  page found describing the enquiry e-mail — [Sreality FAQ (redirects)](https://napoveda.seznam.cz/soubory/Sreality.cz/NEJCASTEJSI_DOTAZY_SREALITY_realitni_kancelare_a_makleri-FIN.pdf)
- Realman's Quantum reality tracks "příchozí poptávky" from the listing portals, so portal leads flow into agency
  software — [Realman PDF](https://blog.seznam.cz/wp-content/uploads/2021/11/quantum-cs.pdf)
- No public standard for broker response time. The search found only mortgage-adviser reviews praising fast replies — [hyponamiru.cz](https://www.hyponamiru.cz/?p=14341)
- Some mortgage portals advertise pre-approval within 24 hours (marketing) — same result set, [hyponamiru.cz](https://www.hyponamiru.cz/?p=17457) (broker + mortgage-adviser synergy episode)

### Inferences
- Lead parser: **do not hard-code sender addresses or field names** for Sreality, Bezrealitky or iDNES until we have
  real enquiry e-mails. Build a parser that takes examples, and ask pilot brokers for 5–10 anonymised enquiries per
  portal.
- Qualifying questions for buyer leads (UNVERIFIED as published practice, but consistent with the reservation and
  mortgage risk sources in §6): financing (hypotéka / předschválení / vlastní zdroje), need to sell own property first,
  time horizon, who decides.
- Tone (UNVERIFIED in this pass, standard Czech business usage): vykání, "Dobrý den, pane Nováku / paní Nováková"
  (vocative case), formal sign-off. Drafts must decline names into the vocative correctly. This is a real NLP risk.

### Gaps
- Enquiry e-mail examples (sender, subject, fields) for Sreality, Bezrealitky, iDNES Reality, Reality.cz.
- Response-time norms, follow-up cadence, phone vs WhatsApp vs SMS share for brokers. No source found.
- Agency blog templates (RE/MAX, Century 21, M&M, Sting, Bidli, Svoboda & Williams) were not reached in this pass.

## 6. Buyer side: rezervace, financing, after reservation

### Takeaway
The reservation contract is not specifically regulated. Fees range from 50–200k Kč to 3–6 % of the price. The money
should go into advokátní, notářská or bank úschova until the vklad. Sources recommend a mortgage-refusal clause.

### Cited Findings
- Reservation fee: "3–6 % of the price" (e.g. 240–480k Kč on 8 M Kč) per one source; "often 50,000–200,000 Kč" per
  another; the amount should be stated explicitly — [pravniprostor.cz](https://pravniprostor.cz/clanky/obcanske-pravo/rezervace-nemovitosti-jak-ma-vypadat-rezervacni-smlouva-kdy-ji-podepsat-jak-funguje-rezervacni-poplatek); [e15](https://www.e15.cz/finexpert/bydlime/rezervacni-poplatek-realitce-co-je-dobre-vedet-1341285)
- The fee is sometimes split between owner and agency, or set equal to the commission. The agency may take only one
  reward (commission or reservation fee) — [e15](https://www.e15.cz/finexpert/bydlime/rezervacni-poplatek-realitce-co-je-dobre-vedet-1341285); [muj-pravnik.cz](https://muj-pravnik.cz/rezervacni-smlouva-pro-prodavajiciho/)
- Úschova: advokátní úschova is recommended, bank úschova is safer but costlier. Money is released after the vklad
  into the katastr — [epravo.cz](https://www.epravo.cz/top/clanky/rezervacni-smlouva-na-nemovitost-a-nejcastejsi-rizika-pro-kupujici-114223.html); [dostupnyadvokat.cz](https://dostupnyadvokat.cz/blog/rezervacni-smlouva-nemovitost)
- Add a clause for mortgage refusal so the buyer does not lose the fee — [pravniprostor.cz](https://pravniprostor.cz/clanky/obcanske-pravo/rezervace-nemovitosti-jak-ma-vypadat-rezervacni-smlouva-kdy-ji-podepsat-jak-funguje-rezervacni-poplatek)
- Supreme Court case law on reservation contracts with brokers — [epravo.cz](https://www.epravo.cz/top/clanky/vyznamne-rozhodnuti-nejvyssiho-soudu-k-platnosti-zavazku-z-rezervacnich-smluv-uzavrenych-s-realitnimi-zprostredkovateli-117071.html)

### Inferences
- Lead ranking: a reserved buyer whose mortgage is pending is a "commitment with a deadline" (top of list). The
  follow-up skill should surface hypotéka/odhad deadlines mentioned in chats. Leave the legal detail to
  `track-deal-deadlines`.

### Gaps
- What brokers send after reservation (document pack, mortgage-adviser handoff), typical reservation length, and
  cooperation norms with hypoteční poradci. No sourced description.

## 7. After-sale and staying in touch

### Takeaway
Not researched in depth (legal depth is covered elsewhere). Audit 4.6's rule stands: §7 zák. 480/2004 Sb. allows
commercial e-mail to existing customers about similar products, with an opt-out in every message (from the audit,
not re-verified here).

### Gaps
- Předání protocol, utility transfers, review/reference practice, and past-client nurture norms: no sources gathered.

## 8. Market structure and productivity

### Takeaway
About 28,000 licence holders, but only about 15,000 insured (active) brokers (MMR, early 2026). That is one of the
highest broker densities in the EU. Roughly half of transactions involve an agency (old estimates).

### Cited Findings
- MPO: 28,229 entities held the realitní zprostředkování licence in Q4 2025. MMR counts 15,002 insured persons as the
  only indicator of active brokers. The state does not know how many people actually broker. About one broker per
  725 inhabitants (Germany about 1:2,000+). 33 bodies are authorised to run the qualification exam. Benchmarks
  quoted: more than 2 years of practice and dozens of sales; senior brokers 50+ transactions — [e15, 19 Feb 2026](https://www.e15.cz/finexpert/bydleni/vybirate-realitniho-maklere-pozor-na-triky-kvuli-kterym-muzete-prijit-o-miliony-1430812)
- MMR 2021 estimate of active entities: about 11,150–11,300 — [MMR PDF](https://mmr.cz/getmedia/515256e8-c068-4f70-97a9-4f1dfdaa842d/Rok-2021-v-realitnim-zprostredkovani-predbezna-data.pdf.aspx?ext=.pdf)
- Next Reality 2017 study: agencies about half the market (about 150 of 300 bn Kč), total commission about
  7.5 bn Kč/yr, about 14,500 brokers, average gross commission about 43,100 Kč per broker per month; 36 % of
  buyers/sellers used an agency, 17 % of them trusted their broker — [e15 2017](https://www.e15.cz/ceny-bytu/realitni-makleri-na-provizich-vydelaji-7-5-miliardy-rocne-vyplyva-ze-studie-1339700)
- STEM/MARK: about 42 % of Czechs transact on their own; commission level puts off a third of them — [e15](https://www.e15.cz/magazin/dve-petiny-cechu-nevyuzivaji-realitni-kancelare-neveri-provizim-975900);
  MindBridge/RE/MAX: agencies 52 % of the market; ARK's president estimated large agencies take part in up to 50 % of
  transactions — [ČT24](https://ct24.ceskatelevize.cz/clanek/ekonomika/podil-realitnich-siti-na-ceskem-trhu-neustale-roste-276881)
- Self-sellers about 50 % in CZ/SK/IT vs 5 % in Canada — [novinky.cz](https://www.novinky.cz/clanek/bydleni-evropane-realitkam-neveri-136153)

### Inferences
- With about 15k active brokers and roughly half of sales going through agencies, the average broker closes few
  deals a year (the 2017 figure of about 43k Kč gross per month suggests a few deals a year). That favours lightweight,
  no-CRM tools for the long tail of individual brokers.

### Gaps
- No 2024–2026 measurement of the share of sales via RK. The agency-share figures are old and use different
  definitions.
- No public study of broker productivity (deals per broker) newer than 2017.
