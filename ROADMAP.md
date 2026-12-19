# Airealitniakademie Makléř: goals, structure, roadmap and specs

**The one guiding document for designing and building this plugin.** Every pull request that adds or
changes a skill updates this file in the same PR. It is a working document for the people building
the plugin, not for realtors: **delete it before the plugin is published** (realtor-facing text lives
in `README.md`, `NAVOD.md` and `GUIDE.md`). The same goes for `docs/research/`.

Last updated 19. 12. 2026. State described: `main` after PR #10 (version 0.7.2). How to work on
the repository (branches, pull requests, tests): [CONTRIBUTING.md](CONTRIBUTING.md). Written in English;
skill texts stay Czech.

Contents: [1 Goal and focus](#1-goal-and-focus) · [2 Principles](#2-principles) ·
[3 Structure](#3-structure) · [4 Roadmap](#4-roadmap) · [5 Specs](#5-specs-what-each-functionality-does) ·
[6 Definition of done](#6-definition-of-done-for-a-skill) · [7 Open questions](#7-open-questions) ·
[8 Decision log](#8-decision-log) · [9 Background material](#9-background-material)

---

## 1. Goal and focus

**Goal.** Claude skills that guide a Czech realitní makléř through the everyday work of a sale or
a letting and do the heavy lifting with them. Czech language, Czech law, Czech portals from the start.
The guiding rule for every decision: **what makes the realtor's day smoothest** — one install, one
menu, no question asked twice, the same numbers in every output, nothing sent without them.

**Current focus (11. 12. 2026): organisational work.** Running the case from first contact to the
handover: mail, viewings, clients, tasks, documents, contracts and deadlines, with a CRM to keep it
together.

**Not in this plugin for now:** marketing materials (leták, exposé, social posts), the property
website, photo / video / floor-plan work. These will run through the VisuGenie service and its MCP
connector and join later (see [4.5](#45-parked-runs-through-the-visugenie-service-and-mcp)).
**Update 16. 12. 2026:** the connector runs on VisuGenie's dev server, so `marketingove-materialy`
is being built now ([5.11](#511-marketingove-materialy--marketing-through-visugenie-in-progress)). Flyers and exposés stay out.

**CRM: in, but its backend is open.** The CRM from PR #5 is accepted as the working version. Where
it finally runs and how its data is structured on the backend side stay open (see [7.1](#71-crm-backend-v1-decided-v2-to-design)).

**Data on phone and computer alike.** The realtor and Claude reach the realtor's data from the
phone and from the computer. The property folders live in the realtor's Google Drive, not on one
machine (requirement in [3.7](#37-requirement-the-data-lives-in-google-drive)).

**Designed from scratch.** Nothing built so far is fixed. Skills, file layouts and shared rules may be
rewritten or redesigned whenever the design calls for it, until the owner says otherwise.

---

## 2. Principles

These are already written into the shared files; this is the short version.

1. **Czech first:** vykání, Czech skill names, minimum anglicisms, Czech number and date formats
   (`references/styl.md`).
2. **Work starts with a property:** every skill first identifies the property folder, reads it, asks
   only for what is missing, saves its result back (`references/slozka.md`).
3. **Evidence over opinion:** every fact carries its origin label (viděno / uvedl uživatel /
   inzerát uvedl / doklad / odhad); asking prices are never presented as sale prices.
4. **Draft → approval → final:** text first, PDF or anything external only after the realtor's yes.
5. **Scripts calculate, the model talks:** medians, valuations, cash flow, viewing slots, reminders
   and deadlines are computed by tested scripts.
6. **Compliance as fixed slots and checks:** PENB class (G when missing), broker name with IČ, one
   all-in price, property type from the kolaudace, labelled area type (`references/pravidla.md`).
7. **Nothing leaves without permission:** no sending, publishing, signing, paying, or contacting third
   parties. The plugin writes drafts and tentative calendar holds; the realtor sends and confirms.
8. **How we speak about the law:** "Vychází z právní úpravy ke dni [datum]; podrobné posouzení vám dá
   váš advokát nebo notář." once per output; § numbers on every legal date; clauses are "stojí za
   kontrolu s advokátem", never "neplatné"; the safer reading where the law is unclear. The
   "verified as of" date lives only in `references/pravidla.md`.
9. **Sources are paraphrased and linked;** no third-party texts or branding.

---

## 3. Structure

### 3.1 The plugin repository (main, 0.7.2)

```
airealitniakademie-makler/
├── .claude-plugin/
│   ├── plugin.json                      # airealitniakademie-makler, 0.7.2
│   └── marketplace.json                 # marketplace "airealitniakademie"
├── README.md · NAVOD.md (cs) · GUIDE.md (en) · CONTRIBUTING.md (builders)
├── ROADMAP.md                           # this file; deleted before publishing
├── docs/research/                       # research report + notes; deleted before publishing
├── references/                          # shared by every skill
│   ├── styl.md                          # language, formats, origin labels, how to ask and end
│   ├── slovnik.md                       # Sreality codelists, areas, PENB, floors, price, listing state
│   ├── slozka.md                        # working root, registry, property folder, who reads/writes what
│   └── pravidla.md                      # permission, law talk, advert slots, 39/2020, AML, GDPR, scripts
└── skills/
    ├── zacit/                           # menu, registry, first setup
    │   └── scripts/ nemovitosti.py priprava.py pdf.py kopie.py (+ tests)   # shared: PDF, Drive working copy
    ├── pruzkum-trhu/                    # market evidence
    │   └── scripts/ souhrn.py (+ test) · references/ postup.md format.md
    ├── ocenit-nemovitost/               # the one valuation method
    │   └── scripts/ vypocet.py (+ test) · references/ metody.md vstup-a-fotky.md vystup.md
    ├── nabidka-pro-prodavajici/         # seller pitch: podklad → A4 PDF
    │   └── scripts/ kontrola.py (+ test)
    ├── analyzovat-investici-do-nemovitosti/  # investment analysis: karta + profil → PDF, XLSX
    │   └── scripts/ engine.py report.py export_xlsx.py test_kontrolni.py
    ├── napsat-inzerat/                  # portal fields + popis, compliance check
    │   └── scripts/ kontrola_inzeratu.py (+ test)
    ├── marketingove-materialy/          # photos, video, posts, floor plan, site via VisuGenie MCP
    ├── pudorys/                         # thin entry point for floor plans; uses marketingove-materialy refs
    │   ├── references/ visugenie.md fotky.md vystupy.md
    │   └── scripts/ poradi.py (+ test) · assets/ fotky-priklad.json
    └── asistentka/                      # PR #5: mail, viewings, CRM, tasks
        ├── assets/crm.html              # CRM artifact template
        ├── references/ nastaveni.md beh.md prohlidky.md ukoly.md crm.md
        ├── scripts/ casy.py dojezdy.py terminy.py pripominky.py stav.py (+ 5 tests, 67 total)
        └── evals/                       # 8 sample e-mails, CRM fixture, expected results
```

### 3.2 The realtor's working root (in their Google Drive)

It lives in Google Drive ([3.7](#37-requirement-the-data-lives-in-google-drive)); skills reach it
through the Google Drive connector and work in a copy inside the Claude app's container. A local
folder is used only for development in Claude Code.

```
Nemovitosti/
├── nemovitosti.json          # registry: which properties exist (zacit/nemovitosti.py)
├── makler.md                 # broker profile: name, firm, IČ, usual commission, brand
├── asistentka.md             # assistant settings (PR #5)
├── .priprava.json            # first-setup result (zacit/priprava.py)
├── .asistentka/              # assistant working files, CRM template copy (PR #5)
└── Novák – Vinohradská 12/   # one folder per case: "Příjmení – Ulice číslo"
    ├── nemovitost.md         # case card, every line with an origin label
    ├── doklady/              # LV, PENB, contracts…; assistant saves mail attachments here
    ├── fotky/                # originals; edited versions in fotky/upravene/ (later, VisuGenie)
    ├── pruzkum-trhu.json/.md # pruzkum-trhu
    ├── oceneni.md            # ocenit-nemovitost ("## Výsledek" block on top)
    ├── nabidka/              # nabidka-pro-prodavajici: cisla.json, podklad.md, PDF
    ├── investice/            # analyzovat-investici-do-nemovitosti
    ├── inzerat.json/.md      # napsat-inzerat
    ├── stav.md               # case status, rewritten by the assistant (PR #5)
    ├── katastr.md            # public cadastre data (PR #5)
    ├── okoli.md              # zoning plan and surroundings links (PR #5)
    ├── zakazka.md            # planned: prevzit-zakazku checklist
    └── terminy.md            # planned: hlidat-terminy timeline
```

### 3.3 Where state lives

| Layer | Holds | Owner | Source of truth for |
|---|---|---|---|
| **Registry** `nemovitosti.json` | Which cases exist, folder name, open/closed | `zacit/scripts/nemovitosti.py` | The list of cases and their folders |
| **Property folder** | Documents, photos, every skill's output | Each skill for its own files | Facts about the property and all work products |
| **CRM** (artifact database, PR #5) | Cases with phase, clients, communication log, viewings, tasks, run log, today's summary | `asistentka` (phase changed only by the realtor) | People, communication, phases, viewings, tasks |
| **Connected services** | Mail (Gmail / Outlook), calendar | The realtor | Messages, drafts, appointments |

The CRM case record points to its folder through `nemovitosti.slozka`. **Two lists of cases exist**
(registry and CRM); keeping them in step is an open point ([7.1](#71-crm-backend-v1-decided-v2-to-design)).

### 3.4 Skills: what each reads, writes and calls

| Skill | Status | Reads | Writes | Calls |
|---|---|---|---|---|
| `zacit` | built | registry, `makler.md` | registry, `makler.md`, new folder + `nemovitost.md`, `.priprava.json` | hands over to any skill |
| `pruzkum-trhu` | built | `nemovitost.md`, photos, older evidence | `pruzkum-trhu.json`, `pruzkum-trhu.md` | — |
| `ocenit-nemovitost` | built | `nemovitost.md`, evidence, photos, doklady | `oceneni.md` | `pruzkum-trhu` if missing / >60 days |
| `nabidka-pro-prodavajici` | built | all of the above, `makler.md` | `nabidka/` | `ocenit-nemovitost` |
| `analyzovat-investici-do-nemovitosti` | built | `nemovitost.md`, evidence (rents), `oceneni.md` | `investice/` | `pruzkum-trhu`, `ocenit-nemovitost` |
| `napsat-inzerat` | built | `nemovitost.md`, doklady, `oceneni.md`, `makler.md` | `inzerat.json`, `inzerat.md` | — |
| `marketingove-materialy` | in progress | `nemovitost.md`, `inzerat.json`, `oceneni.md`, `makler.md`, `fotky/` | `fotky/upravene/`, `marketing/` | VisuGenie MCP; hands over to `napsat-inzerat` |
| `pudorys` | in progress | sketch / scan in the folder or chat | `fotky/upravene/pudorys*`, `marketing/pudorys.md` | VisuGenie MCP |
| `asistentka` | built | mail, calendar, CRM, `nemovitost.md`, `inzerat.md` | mail drafts, tentative holds, CRM, `stav.md`, `katastr.md`, `okoli.md`, `doklady/`, `fotky/` | `pruzkum-trhu`, `napsat-inzerat`, `ocenit-nemovitost` |
| `hlidat-terminy` | planned | `doklady/` contracts, `nemovitost.md`, CRM | `terminy.md`, CRM tasks, mail draft for parties | — |
| `prevzit-zakazku` (working name) | planned | `doklady/`, `nemovitost.md`, `makler.md`, `katastr.md` | `zakazka.md`, CRM tasks, mail draft to the owner | `hlidat-terminy` for contract dates |

### 3.5 The case lifecycle: the backbone of the organisational work

The CRM phases from PR #5 are the spine. Each phase lists who helps, built (✓) or planned (○).

| Phase (`faze`) | What happens | Skills |
|---|---|---|
| `nabor` Nábor | Owner contact, meeting, price, pitch | ✓ `zacit` (new case) · ✓ `pruzkum-trhu` · ✓ `ocenit-nemovitost` · ✓ `nabidka-pro-prodavajici` · ✓ `asistentka` (owner mail → "new case?") |
| `smlouva` Podpis smlouvy | Smlouva o RZ, katastr extract, exclusivity, documents, AML | ○ `prevzit-zakazku` · ○ `hlidat-terminy` (withdrawal windows, exclusivity end) · ✓ `asistentka` (tasks from mail) |
| `priprava` Příprava | Listing text, photos | ✓ `napsat-inzerat` (assistant drafts it on phase change) · ◐ `marketingove-materialy` (photos, video, posts, floor plan, site via VisuGenie) |
| `inzerce` Inzerce a prohlídky | Enquiries, viewings, feedback, owner updates, price review | ✓ `asistentka` (replies, slots, holds, feedback, owner summary, price podklad via `ocenit-nemovitost`) |
| `rezervace` Rezervace | Reservation contract, fee, mortgage | ○ `hlidat-terminy` (clauses, dates) · ✓ `asistentka` (phase proposal, tasks) |
| `prevod` Kupní smlouva a převod | Kupní smlouva, úschova, návrh na vklad, vklad, payout | ○ `hlidat-terminy` |
| `uzavreno` Uzavřeno | Handover, SVJ notice, taxes, close the case | ○ `hlidat-terminy` (post-close dates) · ✓ `zacit` (`uzavrit`) |

Investor work (`analyzovat-investici-do-nemovitosti`) sits beside the lifecycle.

### 3.6 Where it runs

**Main target: the Claude app** on the computer (Chat and Cowork) and on the phone. Realtors will
not use Claude Code; it is where we build and test. **Every script must run in the app's cloud
container** (requirement, 11. 12. 2026): standard Python plus what the container has or can install
from PyPI, no network calls the container may block without a fallback, nothing that must persist
between conversations.

| Environment | What works |
|---|---|
| **Claude app, Chat and Cowork** (Add marketplace from this repository; main target) | Skills and scripts in the cloud container, connectors (Google Drive required), artifact CRM; Cowork adds **scheduled assistant runs** (only while the app is open) |
| **Claude on the phone** (iOS / Android app) | Planned per [3.7](#37-requirement-the-data-lives-in-google-drive): look-ups and small additions through the Google Drive connector and the CRM; no scheduled runs. Whether uploaded skills appear in the phone app is unverified ([7.4](#74-still-unverified)) |
| **Claude Code** (build and test) | Everything: folders, scripts, plugin install via marketplace |
| **Plain chat without files** | Skills work from attachments; no folders; one Claude project per property recommended |

How the scripts meet the container requirement:

| Need | In the container |
|---|---|
| PDF (seller pitch, investment report) | `skills/zacit/scripts/pdf.py` tries Playwright, Chrome / Chromium in the system, then WeasyPrint; exit code 2 → the skill hands over HTML. `priprava.py instalovat` tries `pip install weasyprint`, then Playwright + Chromium |
| Charts and XLSX | `matplotlib`, `openpyxl`; checked and installed by `priprava.py` |
| Address lookup (RÚIAN) | `dojezdy.py geokoduj` prints the query URL when it has no network; Claude fetches it with its web tool and reruns with `--odpoved <file>` |
| Travel times (Mapy.com) | Falls back to the distance estimate (`odhad_minut`) when the API is unreachable |
| Installs | Last only for the current conversation; `.priprava.json` keeps the realtor's answer, not the installed state |
| Everything else | Standard library only |

### 3.7 Requirement: the data lives in Google Drive

**Requirement (11. 12. 2026).** The working root `Nemovitosti/` with every property folder lives in
the realtor's Google Drive. The realtor and Claude must be able to reach it **from the phone and from
the computer**. The CRM is a claude.ai artifact and is already reachable from both. Local-only storage
is not a target.

**The Google Drive connector is required** and is the one way skills reach the files, on the computer
and the phone alike. Install asks for it ([NAVOD.md](NAVOD.md)); without it the plugin works only with
attached files. Storage, sync between devices, backup and access from the realtor's phone (Google
Drive app) all come from Drive, so the plugin builds none of that itself.

| | How it works |
|---|---|
| Reading | Search the `Nemovitosti` folder, read any file in it (Markdown, JSON, PDF, photos, documents the realtor added) |
| Writing | Create files and update files Claude created ([help article](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors), [connector docs](https://claude.com/docs/connectors/google/drive)) |
| Scripts | Claude copies the inputs from Drive into the app's cloud container, runs the script there ([3.6](#36-where-it-runs)) and saves the result back to Drive |
| Computer sync (optional) | Google Drive for desktop may also sync the folder to the computer for the realtor's own use; skills still go through the connector |

**Rules every skill follows** (to be written into `references/slozka.md` when built):

1. **Finding the root.** The folder `Nemovitosti` in the realtor's Drive, found through the connector;
   created by `zacit` on first use. Remember its id.
2. **Every write goes through the connector.** Then every file the plugin writes is one Claude created,
   which the connector can update later. Writing the same files through a synced folder (Cowork,
   Claude Code) would create files the connector may not be allowed to update, so skills don't.
3. **What the realtor adds by hand is read-only.** Photos, scans and documents the realtor drops into
   a folder were not created by Claude: the connector can read them but not move, rename or delete
   them. Skills refer to them where they are and never reorganise them; a mail attachment the
   assistant saves is a new file Claude creates in `doklady/`.
4. **Shared files survive two writers.** The registry and other shared files are small and rewritten
   whole. Before writing, read the current version; never write from a copy read earlier in the
   conversation.
5. **Readable on the phone.** Whatever the realtor opens in the Google Drive app reads well there:
   short, most important first. Which outputs need a PDF or Google Doc version instead of Markdown is
   open.
6. **No script, no guess.** If a script cannot run, the skill says so and leaves the step for later; it
   never computes in its head.
7. **Scheduled runs stay on the computer.** The assistant's runs need the desktop app open; the phone
   only triggers manual work.

**Verify before building** (also in [7.4](#74-still-unverified)):

- Updating a file Claude created earlier, from a later conversation and from the phone.
- That files the realtor added by hand can be read, including photos and PDFs, and copied into the
  container for scripts.
- Which Drive connector tools work in the Claude phone app.
- Creating a file inside a given subfolder (e.g. `doklady/`) and creating folders.
- How the Drive app on the phone shows `.md` files.

**Built in PR #8 (0.6.0), not yet tried in the Claude app.** How it works
(`references/slozka.md`):

1. **Working copy.** A skill downloads `nemovitosti.json`, `makler.md`, `.priprava.json` and an empty
   folder for every case into `/tmp/Nemovitosti/`, then the text files of the case it works on.
   Photos and PDFs are viewed through the connector and downloaded only when a script needs them.
2. **`kopie.py zapamatovat`** records the copy's state right after download.
3. Scripts run unchanged with `--koren /tmp/Nemovitosti`.
4. **Save step** (every skill, after every output): `kopie.py zmeny` lists new and changed files;
   new ones are created on Drive in the same path, changed ones replaced; nothing is deleted. The
   registry is re-downloaded just before saving and the change replayed if someone else changed it.
5. **`nemovitosti.py zaznamenat`** stores in the registry what is done and when the case was last
   worked on, so the overview is right without downloading every folder. This also gives every work
   skill a record of finishing ([gap 1](#33-where-state-lives) is still open for the CRM).
6. Older versions are kept by saving the old content as a new dated file, never by renaming.
7. A local folder (Claude Code) skips the copy; without Drive and folders, skills use attachments.
---

### 3.8 Skill hierarchy: one entry, seven phases (agreed direction, 18. 12. 2026)

From the 17. 12. flow notes ("Real Estate Agent Skill – Flow") and the evaluation doc
(https://claude.ai/artifact/UMNHJGkGWUdDdhy4aSH7XS). Small single-purpose skills stay; `zacit` is
the one entry point and knows the phases; skills hand over through the property folder and the CRM.

| Phase | Skills | Notes sections | State |
|---|---|---|---|
| Entry | `zacit`: grows a full onboarding run (VisuGenie, mail, calendar, Drive, brand, tone, CRM, assistant cadence) | 1 | built, onboarding to extend |
| 1 Win the listing | `pruzkum-trhu`, `ocenit-nemovitost`, `nabidka-pro-prodavajici` (+ staging preview from the owner's photos) | 2 | built; Tom's pitch skill to compare |
| 2 Take it on | `prevzit-zakazku`: document checklist (LV, PENB, contract), material plan, credit budget | 3 | planned (wave 2c) |
| 3 Market it | `napsat-inzerat` (tone choice), `marketingove-materialy`, `pudorys` | 4–9 | built |
| 4 Publish it | `inzerce`: listing package for the portal or export software, listings kanban | 10 | new |
| 5 Sell it | `asistentka` (+ morning briefing, feedback, buyer matching, weekly owner report, stale listing, urgent mail), `analyzovat-investici-do-nemovitosti` | 11–14, 17, 19 | built, extensions new |
| 6 Close | `hlidat-terminy` (+ handover protocol with meter readings) | 18 | planned (wave 2b) |
| 7 Aftercare | `pece-o-klienty`: sold post, review request, one-year check-in, birthdays | 15 | new |
| Ongoing | `obsah-na-site`: real estate news as carousel posts on a schedule | 16 | new |

## 4. Roadmap

### 4.1 Done

| PR | What |
|---|---|
| #1 Vlna 0 | Plugin skeleton, `styl`, `slovnik`, `slozka`, `pruzkum-trhu` |
| #2 Vlna 1 | `pravidla`, `ocenit-nemovitost`, `nabidka-pro-prodavajici`, `analyzovat-investici-do-nemovitosti`, `napsat-inzerat`, `zacit`; rename to Airealitniakademie Makléř |
| #3 | Work starts with a property: `Nemovitosti/` registry, choose or create a folder |
| #4 | NAVOD (cs) / GUIDE (en), first setup, Windows / macOS / Linux |
| #5 Vlna 2a | `asistentka` (mail, viewings, CRM, tasks), this roadmap, and the review fixes below |
| #7 | Scripts run in the Claude app's cloud container: shared `pdf.py`, offline address lookup, first setup for the container (0.5.1) |
| #8 | Property folders on Google Drive through the connector: working copy, `kopie.py`, save step in every skill, `nemovitosti.py zaznamenat` (0.6.0) |

### 4.2 Done: wave 2a — `asistentka` (PR #5)

Merged on 11. 12. 2026 with these review fixes:

1. **Menu and docs keep deal deadlines as "coming"** (`zacit`, NAVOD, GUIDE) until `hlidat-terminy`
   ships; GUIDE now also describes the assistant.
2. **README "Další vlny"** follows this roadmap's order and links to it (`odpovedi-zajemcum` dropped).
3. **Where client data lives** is stated in NAVOD and `pravidla.md`: the CRM holds names, e-mails and
   phones in a claude.ai artifact in the realtor's account; the realtor is the controller; records are
   found, listed and removed on a client's request.
4. **`katastr.md` keeps owners by name and share only** (no birth date or address). Automated reading
   of ČÚZK pages is still unverified; the skill stops at any CAPTCHA.

Known limits to carry, not blockers: Outlook writing untested; multi-day scheduled runs untested;
the 8 eval e-mails are synthetic (real portal enquiry formats are unverified).

### 4.3 Now: wave 2b — `hlidat-terminy`, then wave 2c — `prevzit-zakazku`

Order and why:

1. **`hlidat-terminy` first.** It covers the phases where mistakes cost money (rezervace, převod), the
   law behind it is the best-sourced part of our research, the assistant already saves contracts into
   `doklady/` and proposes these phases, and `casy.py` already has the Czech holiday logic.
2. **`prevzit-zakazku` second.** Simpler; mostly a checklist. Feeds `hlidat-terminy` with the brokerage
   contract dates.

### 4.4 Then: wave 3 — more channels and pilot feedback

1. **Seznam mail** for `asistentka` (most common Czech freemail; no connector): IMAP or forwarding to
   Gmail — test which works.
2. **WhatsApp** for `asistentka`: read a chat export (.txt / .zip) on request; drafts only.
3. **CRM backend decision** ([7.1](#71-crm-backend-v1-decided-v2-to-design)) once pilots have used it.
4. Pilot feedback round across all skills (real enquiry e-mails, real contracts, real documents).

### 4.5 Now in parallel: runs through the VisuGenie service and MCP

**16. 12. 2026:** the connector runs on dev (VisuGenie draft PR #230, steps 1–5), so the overarching
skill `marketingove-materialy` is being written ([5.11](#511-marketingove-materialy--marketing-through-visugenie-in-progress)).
Earlier text kept for the agreements it records:


`marketingove-materialy`, `web-nemovitosti`, photo edits, clips, floor plans. They join when the
VisuGenie connector runs again (its spike is VisuGenie PR #227, not running anywhere since 9. 12. 2026).
Agreed when they come: one install for Czech realtors; the photo skill saves into the property folder
(`fotky/upravene/`), not into its own `VisuGenie/<project>/`; the VisuGenie project carries the folder
name; the photo skill gets a Czech wording line.

### 4.6 Before publishing

Delete this file and `docs/research/`; final pass on README / NAVOD / GUIDE; version 1.0.0; pilot sign-off.

### 4.7 Next: new skills and extensions from the flow notes (order open)

**ChatGPT later (Anton, 19. 12.):** Claude first. The VisuGenie connector alone already works in
ChatGPT (web and desktop, 16. 12.); packaging the skills for ChatGPT (one ZIP per skill with the
shared `references/` copied in) comes after.
**Feedback inbox** ([5.12](#512-feedback-inbox--wishes-missing-features-and-issues-v1-core), v1 core).
`inzerce` (v1 = a ready package for manual entry or the agency's export software), `asistentka`
extensions (morning briefing per viewing, feedback dictated in a new chat and matched by calendar,
structured buyer requirements and matching, weekly owner report, stale-listing case, `problem` mail
category), `pece-o-klienty`, `zacit` onboarding. SMS: text for the realtor to copy in v1.
**After the pilot** (Anton, 19. 12.): `obsah-na-site` (news carousel), an SMS gateway, and real portal
or export-software integration (v1 `inzerce` only builds the ready package). Backend asks for VisuGenie: staging fly-in clip, property-site visit analytics, sign-up
through the connector.

---

## 5. Specs: what each functionality does

Built skills are summarised; their `SKILL.md` is the detailed source. Planned skills are specified
here in full, as the brief for building them.

### 5.1 `zacit` — start, menu, cases (built)

- **Triggers:** "začít", "co umíš", "nová zakázka", "moje nemovitosti", or unclear which skill.
- **Does:** first setup once (`priprava.py zkontrolovat/instalovat/odmitnout`, asks once about
  installing PDF/XLSX libraries); finds the working root; lists open cases with what is done; shows the
  menu of **existing skills only**; creates a case folder from an address (`nemovitosti.py zalozit`);
  keeps `makler.md` (asked once, when first needed); hands over to the right skill.
- **Rule:** things the plugin cannot do yet get one sentence ("připravuje se") and an offer of what it
  can do now.

### 5.2 `pruzkum-trhu` — market evidence (built)

- **Does:** evidence only, never a value. Subject profile → Sreality search, agent-supplied exports,
  ČÚZK/ČSÚ quarterly context. 12–20 candidates → 5–8 comparables, widening one criterion at a time;
  opens every detail page and looks at the photos.
- **Rules:** Sreality prices are all-in; DV price = sum of all payments; never mix area types or
  ownership; asking ≠ sale; no CAPTCHA bypass; no contacting other agents.
- **Output:** `pruzkum-trhu.json` + `souhrn.py` summary (median Kč/m², quartiles, counts, warnings).
- **Reused by:** valuation, pitch, investment, assistant. Reused as-is if younger than 60 days.

### 5.3 `ocenit-nemovitost` — the one valuation method (built)

- **Does:** reads folder, evidence and photos; comparative method with justified corrections, plus
  income, DCF, cost and residual where data exists; each method gets a status; separates **value**
  (range, point estimate, basis, confidence) from **asking-price strategy**.
- **Output:** `oceneni.md` starting with a `## Výsledek` block other skills read.
- **Rules:** not a znalecký posudek; no averaging of methods; no flat discount from asking prices.
  When called by another skill it asks nothing that skill already knows.

### 5.4 `nabidka-pro-prodavajici` — seller pitch (built)

- **Does:** reads LV, photos, meeting transcript; price via `ocenit-nemovitost`; builds `cisla.json`,
  checks it with `kontrola.py`, writes the editable `podklad.md`, **stops**; after edits re-checks;
  A4 PDF only after approval.
- **Rules:** disclaimer on the cover, a limits section, broker identification with IČ, no LV data that
  is not in the documents, personal data warning on hand-over.

### 5.5 `analyzovat-investici-do-nemovitosti` — investment analysis (built)

- **Does:** step A property card once (rents and prices from `pruzkum-trhu`, value from
  `ocenit-nemovitost`, variants, costs); step B per investor (cash flow, mortgage, § 9 tax, return,
  scenarios, maximum price, verdict against the investor's criteria) → PDF + XLSX.
- **Rules:** `engine.py` computes everything; Czech terms first; orientational tax; ČNB investment
  mortgage limits from `ceska-pravidla.md`.

### 5.6 `napsat-inzerat` — listing text and fields (built)

- **Does:** gate (signed smlouva o RZ? which name and IČ?), reads the folder, asks 4–6 missing items,
  fills Sreality fields from `slovnik.md`, writes the popis (≤3 000 characters, descriptive house style),
  checks with `kontrola_inzeratu.py --opravit`, saves `inzerat.json` / `inzerat.md` as a draft.
- **Rules:** the fixed advert slots; refuses discriminatory exclusions; never publishes.

### 5.7 `asistentka` — mail, viewings, CRM, tasks (built, PR #5)

**Purpose.** A virtual assistant that keeps the realtor's inbox, calendar and cases in order and
prepares everything it can, so nothing slips. It never sends, confirms, signs, publishes or pays.

**Modes and triggers.**

| Mode | Trigger | Reference |
|---|---|---|
| Setup | "nastav asistentku"; no `asistentka.md` | `references/nastaveni.md` |
| Scheduled run | scheduled task "plánovaný běh" (2–3× a day) | `references/beh.md` — no questions, short summary |
| Manual run | "projdi poštu", "co je nového" | `references/beh.md` — may ask |
| Viewings | "naplánuj prohlídky", "potvrdil termín" | `references/prohlidky.md` |
| Tasks | "přidej úkol", "co mi utíká", "stav zakázky" | `references/ukoly.md` |
| Test | "zkušební běh" | `evals/README.md` |

**Setup** (once): checks the mail and calendar connectors (Gmail + Google Calendar, or Outlook /
Microsoft 365); home base for viewings (geocoded via RÚIAN); viewing hours, length, buffer and
transport; calendar mode (tentative holds, recommended, or proposals only); how often to run
(default 3× on working days); optional Mapy.com key; starting data (90 days of mail, an existing CRM /
Excel export, or empty, plus existing folders); broker profile. Publishes the CRM artifact from
`assets/crm.html` and writes `asistentka.md`.

**One run:**
1. Load state (`asistentka.md`, `makler.md`, CRM collections, last run time).
2. **Classify** new mail: `poptavka_prohlidky`, `dotaz`, `potvrzeni`, `zruseni` / `presun`,
   `vlastnik`, `ostatni`; confirmations and cancellations first, then viewing requests. Portal
   e-mails: the lead's contact comes from the body, not the sender.
3. **Match** to a case by listing number / URL → address → thread → earlier mail; never guess
   (uncertain → "k přiřazení"). Find or create the client. Log one-sentence summaries only.
4. **Draft replies** in the same thread (portal mails: a new e-mail to the lead); facts only from CRM
   and the folder, unknowns as `[DOPLNIT: …]`.
5. **Viewings:** `terminy.py` proposes 2–3 slots from the calendar, travel times (`dojezdy.py`:
   RÚIAN geocoding, estimate or Mapy.com), working hours, holidays and the lead's preferences; places
   tentative holds (if that mode is on); on confirmation releases the rest; expired holds are released with a draft note.
6. **Sent mail:** links the realtor's sent replies to threads; promises in sent mail become tasks.
7. **Tasks, phases, preparation:** tasks from promises and requests in mail; **phase proposals only**
   (`navrh_faze`; the realtor confirms in the CRM page); reminders computed by `pripominky.py`
   (unanswered mail, overdue tasks, idle cases, missing viewing feedback, owner summary, price review);
   prepares what it can: attachments into `doklady/` / `fotky/`, `katastr.md`, `okoli.md`, a
   `pruzkum-trhu` + `napsat-inzerat` draft when a case reaches `priprava`, an `ocenit-nemovitost`
   podklad for a price talk.
8. **Write** `stav.md` per touched case (`stav.py`), the run log and `souhrn/dnes`.
9. **End:** 1–3 sentences, the CRM link, 2–3 concrete next steps.

**CRM data model (current, `references/crm.md`).** Collections: `nemovitosti` (address, kind, type,
layout, price, `faze`, `navrh_faze`, owner, folder, listings, location, last activity), `klienti`,
`komunikace` (direction, category, one-line summary, draft state), `prohlidky` (navrzeno → predbezne
→ potvrzeno → probehlo / zruseno, calendar event id, feedback), `ukoly` (otevreny / pripraveno /
hotovo), `behy`, `souhrn/dnes`, `stav/beh`. Rules: read before write with versions; never change
`faze` or fields the realtor edited; no full e-mail texts; every record has a `zdroj`; Prague time with
offset; deterministic IDs.

**Status:** 67 script tests, 8-mail eval set, live run on test Gmail + Google Calendar worked. Open:
Outlook writes, multi-day scheduled runs, Seznam, WhatsApp, backend.

### 5.8 `hlidat-terminy` — deal deadlines (planned, wave 2b)

**Purpose.** Read the deal's Czech documents, build one dated timeline from reservation to the
handover and after, point out what is worth checking, and keep the realtor and both parties ahead of
every date. Built on primary law; dates from the documents always win.

**Triggers.** "hlídej termíny", "co nás čeká", "kdy bude zapsáno", "přišla rezervační / kupní
smlouva"; a contract appearing in `doklady/`; the assistant proposing `rezervace` or `prevod`.

**Reads.** `doklady/` (smlouva o RZ, rezervační smlouva, smlouva o smlouvě budoucí, kupní smlouva,
smlouva o úschově, úvěrová smlouva, návrh na vklad / vyrozumění katastru, smlouva o převodu
družstevního podílu, předávací protokol), `nemovitost.md`, CRM case and clients, the previous
`terminy.md`.

**What it extracts and computes** (per document; every statutory rule carries its §):

| Document / step | Dates and points |
|---|---|
| Smlouva o RZ (39/2020) | Signing; katastr extract ≤3 working days old at signing, else 14-day withdrawal (§ 11); exclusivity end (≤6 months with a consumer) and the extension window opening 30 days before (§ 17(4)); commission due no earlier than the realitní smlouva (§ 19); deposit ≤2/3 of commission |
| Rezervační smlouva | Parties (2 or 3), fee and due date, who holds it, end date, deadline for the next contract, mortgage condition, refund. **Worth checking:** a penalty or forfeiture for not buying; the broker holding money without a separate written request (§ 4); payment called "závdavek" (OZ § 1808); two-party reservation |
| Smlouva o smlouvě budoucí | Výzva deadline = agreed date, else 1 year (OZ § 1785); warn as it nears with no výzva recorded (§ 1788) |
| Kupní smlouva | Signature route (verified / § 25a advokát / e-signature); price and úschova reference; handover date; encumbrances and how they are cleared; SVJ debt confirmation (§ 1186) |
| Úschova | Deposit deadlines; release trigger (**worth checking if release follows filing, not the vklad**); release period; return if the vklad is refused; Garanční fond cap 5 mil. Kč (housing) |
| Mortgage | Drawdown conditions and deadline; usually against the filed návrh for the zástavní právo |
| Katastr | Filing (2 000 Kč; citizenship on the form since 1. 10. 2025); plomba by the next working day; **earliest** vklad = notice date + 20 days (§ 18(1) kat. z.) shown as "nejdříve", not a deadline and not moved; expect ~22 days; reminder if nothing after ~30 days; § 7(2) 30-day window to prove unverified signatures |
| Družstevní byt | No katastr: key date = delivery of the effective transfer contract to the družstvo (ZOK § 601(2)); debts pass |
| After the sale | Handover protocol (meters, keys, defects); new owner notifies the SVJ (§ 1177); buyer's DzNV return by 31 January of the next year (31. 1. 2027 is a Sunday → 1. 2. 2027); seller's income-tax holding test (2 / 5 / 10 years) and reinvestment |

**Counting:** OZ § 605 (days from the next day; weeks / months / years on the matching day or month
end) and § 607 (weekend or holiday → next working day). One tested script, `scripts/lhuty.py`,
reusing the holiday logic of `asistentka/scripts/casy.py` (move `casy.py` to a shared place instead of
copying it). Typical durations are used only when a document says nothing and are labelled "obvyklé".

**Writes.**
- `terminy.md`: timeline table — date, what, kind (**lhůta** / **nejdříve** / **očekávané** /
  **z dokumentu**), source (document + article, or §), who acts, state; then "worth checking with your
  lawyer" points; then missing documents; legal footer.
- CRM `ukoly` with `termin` and `zdroj: "terminy"`; the assistant's reminders then pick them up.
- Calendar entries only after the realtor's yes.
- A plain-Czech update e-mail draft for buyer and seller ("co nás čeká"), never sent.

**Never:** judge a clause invalid, write contract text, file anything at the katastr, handle money.

**Tests and evals:** `lhuty.py` tests (holiday shifts, month ends, 20-day earliest date, 1-year SoSB,
2027 DzNV date); eval set of synthetic contracts until pilots send real (anonymised) ones.

### 5.9 `prevzit-zakazku` — taking on a listing (planned, wave 2c; working name)

**Purpose.** Bridge from "the owner agrees" to "ready to advertise": contract check, documents,
checks, identification — as one checklist the realtor and the assistant can follow.

**Triggers.** "podepisujeme smlouvu", "co potřebuju od vlastníka", "převzetí zakázky"; the case moving
to `smlouva`.

**Steps.**
1. **Contract check** against 39/2020 on the realtor's own template (never our own contract text):
   written form; property, price or rent, commission named (§ 10, else invalid at the client's
   option); not in the same document as the purchase contract (§ 15); no směnky or šeky (§ 16);
   exclusivity a fixed term ≤6 months (§ 17(4)); commission timing and the 2/3 deposit cap (§ 19);
   disclosure of known defects (§ 12). Points are "worth checking", with §.
2. **Documents** with status (have / requested / not needed): LV ≤3 working days old for the signing,
   nabývací titul, PENB (or class G in adverts), kolaudace / způsob využití, SVJ confirmation of no debts
   and fond oprav, existing leases, for DV the družstvo documents.
3. **Checks:** insolvenční rejstřík (public); exekuce (Centrální evidence exekucí — paid lookup, so a
   task for the realtor); katastr data via the assistant's `katastr.md` (plomby, zástavy, věcná břemena).
4. **AML:** a checkpoint "identifikace provedena (datum, kdo)" recorded in `nemovitost.md`; no ID
   numbers or copies in our files.
5. **Owner e-mail draft** listing what is missing; the assistant then tracks the owner's promises.

**Writes.** `zakazka.md` (checklist with statuses and sources), CRM tasks, contract dates handed to
`hlidat-terminy`.

### 5.11 `marketingove-materialy` — marketing through VisuGenie (in progress)

- **Triggers:** "připrav marketing", "uprav fotky", "vyber fotky do inzerátu", "video prohlídka",
  "příspěvek na Instagram", "půdorys", "web nemovitosti", VisuGenie.
- **Flow:** connector check (guide the realtor to add it if missing; no bundled copy) →
  `check_subscription` → property and one VisuGenie project per property, named by the address,
  never the client's surname → which of five materials, and as-is or with virtual staging → **photos always first**: upload all,
  select, order (`poradi.py` checks portal rules and names files), edit on VisuGenie's advice with
  one priced batch and a yes; selection also put into the project's Exposé section in VisuGenie
  (rejects to Drafts; Exposé keeps inclusion, not order — order lives in `fotky.json`, the site
  gallery has its own) → floor plan (sketch / scan / drawing; clean-up, Snapshot with
  show/hide settings, read rooms, furnish, 3D) → video tour (clips from edited photos) → social
  posts (first time: profile and brand as the app's social flow expects them — name, title, phone,
  e-mail, agency, headshot, transparent logo, colours imported from the realtor's website — filled
  or refreshed against `makler.md` and confirmed; also its own entry point any time the details
  change, "změň moje údaje"; then occasion, channels, formats, 2–3 designs; animated posts with a clip background are the
  default (Anton, 16. 12.); the clip is reused or made from the edited photo first) → property site last → save and hand over.
- **Writes:** `fotky/upravene/NN-<room>.jpg` in listing order, `marketing/plan.md`,
  `marketing/fotky.json`, `marketing/pudorys.md`, `marketing/video/`, `marketing/prispevky/<date>-<occasion>/`,
  `marketing/web.md`; registry output `marketing`.
- **Credits (Anton, 18. 12.):** the skill estimates the plan from asset bundles (e.g. 10 photos,
  a 30 s video), the realtor approves **a budget per property**, the skill spends it without asking
  per batch, reports each spend and what is left, and asks for more when it runs out. One automatic
  retry of a failed result counts against the budget.
- **Video (Anton, 18. 12.):** v1 is VisuGenie only: the walkthrough tools (`get_video_options`,
  `create_walkthrough`, `get_walkthrough`, `add_voiceover`, `redo_shot`; VisuGenie PR #232) make the
  room tour, 16:9 and 9:16 (reels). No FFmpeg. Anything more complex later goes to an environment that
  runs code (HyperFrames, an external video skill); HeyGen in the next iteration. Shot rules: living
  room, kitchen, bedroom, balcony and view, garden, pool, parking; skip toilet and hallway.
- **Social additions:** vertical walkthrough as the reel, three reel scripts from the listing text,
  posts for `price_reduced`, `open_house` and `sold`.
- **Rules:** look at every result before judging it;
  honest edits (light, colour, lines, sky fine; staging only labelled „Ilustrační vizualizace“ with
  the original right before it; the label „Vizualizace“ goes only on downloaded copies via the app's Add label, sites and posts don't carry it so the skill writes it into captions and site text (Anton, 16. 12.); never hide defects or change views, layout or fixtures; § 4–5 zák.
  634/1992); floor-plan areas never override areas from documents; PENB, all-in price and broker
  with IČ in every post and on the site; nothing published without an explicit yes.
- **Connector tools used** (VisuGenie PR #230, 16. 12.): photos (`get_photo_options`, `run_actions`,
  `get_results`, `free_edit`, `look_at_image`), Exposé (`get_expose`, `set_expose`, inclusion only),
  `download_with_label` for staged copies, floor plan (`get_floor_plan_settings`,
  `change_floor_plan_settings`, `snapshot_floor_plan`), brand (`get_brand_kit`,
  `read_brand_from_website`, `set_brand_kit`), posts and site tools; new sites get brand colours
  through `config.theme`.
- **Gaps:** walkthrough tools need PR #232 merged and deployed; untested live: posts, site,
  clips, floor plan, brand, Exposé; no eval set yet.

### 5.10 Channels for `asistentka` (planned, wave 3)

- **Seznam:** test IMAP (`imap.seznam.cz:993`, app password — unverified) against forwarding to
  Gmail; pick what needs the least setup.
- **WhatsApp:** the realtor exports a chat (.txt / .zip) into the case folder or a set place; the
  assistant reads it on request, logs and drafts; never sends. Desktop control is a later option.
- **Messenger:** later (78 % reach); same pattern.
- Legal: 1:1 replies to the lead's own enquiry are treated as service replies; anything promotional
  needs consent or an existing client and an opt-out (480/2004, already in `pravidla.md`).

---

### 5.12 Feedback inbox — wishes, missing features and issues (v1 core)

Agreed 18. 12. 2026 as part of the first iteration's core. Every pilot conversation becomes input for
the roadmap without anyone copying chats by hand.

- **Connector tool `send_feedback`** (VisuGenie MCP, free, answers at once): `kind`
  (`bug` / `missing_feature` / `wish` / `praise`), `text` (the realtor's words, summarised),
  `skill` (e.g. `marketingove-materialy`), optional `tool` (the connector tool it concerns),
  `project_id`, client (Claude / ChatGPT, from the audit log's user agent). Linked to the signed-in user
  and team so the team can follow up.
- **Backend:** a `Feedback` model with a Django admin inbox: status (new / seen / planned / done /
  won't do), filters by kind and skill, a count of similar reports. Optional e-mail or Slack ping for
  new bugs. The MCP audit log (`mcp_tool_call` lines) feeds a second list of repeated tool failures
  nobody reported.
- **Shared rule in every skill** (`references/pravidla.md`): when the realtor asks for something the
  pack can't do, or a step fails, offer once „Mám to předat týmu jako přání?“ / „… jako chybu?“ and
  send only after a yes. Also on request any time: „nahlas chybu“, „chtěl bych, aby to umělo …“.
- **Privacy:** the report carries the realtor's wish in their words, never client data (no names,
  addresses, e-mails or phones of owners and buyers, no listing text); the skill strips it before
  sending and shows the summary first.
- **Works everywhere** the connector works (Claude app, Claude Code, Cowork, ChatGPT). Without the
  connector the skill tells the realtor where to write instead (support e-mail, to be set).
- **Status:** the skill rule is in `references/pravidla.md` ("Přání a chyby pro tým", 19. 12.); until
  the tool exists, reports are kept in `<kořen>/zpetna-vazba.md`. The tool and the inbox are still to
  build on VisuGenie `feature/mcp-connector`.

## 6. Definition of done for a skill

1. `SKILL.md` in Czech, reads `pravidla` / `styl` / `slozka` (and `slovnik` where relevant), starts
   with "Která nemovitost".
2. Its files added to `references/slozka.md` (tree + "Kdo co čte a zapisuje").
3. Every calculation in a script with tests; all test suites pass; `claude plugin validate` passes.
4. An eval set where the skill reads messages or documents (pattern: `skills/asistentka/evals/`).
5. `zacit` menu and hand-over table updated; "coming soon" sentence still true.
6. README table, NAVOD and GUIDE updated; `plugin.json` version bumped.
7. **This roadmap updated** in the same PR (status, structure, decisions).

---

## 7. Open questions

### 7.1 CRM backend (v1 decided, v2 to design)

**Decided (Anton, 18. 12. 2026):** v1 keeps the artifact-database CRM (Claude only; ChatGPT can't open
it) and gives the realtor a ready listing package to enter by hand or through their export software.
v2: the CRM moves behind the VisuGenie MCP (works in Claude and ChatGPT, phone and computer) and
VisuGenie registers as Sreality export software (XML-RPC import, `import.sreality.cz/RPC2`).
`references/crm.md` stays the contract, so skills don't change when the backend does. Email: Gmail
and Outlook connectors; Seznam mail needs forwarding (wave 3). Agency software APIs (Realman, Poski,
Realitní Správce, …) are out of scope for now (Anton, 18. 12.).

Still to settle for v2:

- **Where it runs:** claude.ai artifact database (now) / VisuGenie backend behind the MCP connector /
  file in `Nemovitosti/` on Google Drive. Must work on the phone and the computer
  ([3.7](#37-requirement-the-data-lives-in-google-drive)). Weigh: works in Claude Code and the app
  alike; office teams sharing one CRM; backup and export; who is the data processor.
- **Structure:** keep `references/crm.md` as the contract between skills and storage so the backend can
  change without touching skills; decide which collections are core.
- **One list of cases:** registry `nemovitosti.json` and CRM `nemovitosti` both list cases. Proposal to
  decide: registry = folders, CRM = case state, linked by `slozka`; `zacit` and the assistant keep them
  in step.
- **Personal data:** retention of leads who never bought; deletion and export on request (the rule
  is in `pravidla.md`, but there is no tool or CRM-page button for it yet).

### 7.2 Owner decisions still open

- Working name `prevzit-zakazku` and its scope (is it its own skill or part of `asistentka`?).
- Where shared script code lives. For now in `skills/zacit/scripts/` (`nemovitosti.py`, `pdf.py`), which
  other skills call as `<skill>/../zacit/scripts/…`; `casy.py` is still only in `asistentka`.

### 7.3 For pilot realtors

Real portal enquiry e-mails (Sreality, Bezrealitky, iDNES, Reality.cz); phone / WhatsApp / SMS /
Messenger split and reply rhythm; real anonymised contracts (reservation, kupní, úschova); typical
reservation length and fee; their intake checklist and předávací protokol; Seznam setup in practice;
whether leads already land in agency software; seller-side, buyer-side or both.

### 7.4 Still unverified

Automated reading terms of ČÚZK Nahlížení and Sreality pages; text limits on iDNES, RealityMix,
Bezrealitky; Seznam IMAP and app passwords; WhatsApp export as an input; Outlook write access;
whether Czech realtors mostly work for the seller. Google Drive on the phone: whether the connector can
update or move files written on the computer through sync, which connector tools and skill scripts
work in the mobile app, photo upload into a property folder, `.md` display in the Drive app
([3.7](#37-requirement-the-data-lives-in-google-drive)). Plugin installed in the app: whether skills can read files outside their own folder (shared `references/`, `<skill>/../zacit/scripts/`); if not, a release must copy the shared files into each skill. Claude app container: which PDF route works there (Playwright, a system Chromium or WeasyPrint after
`pip install`); whether skills reach ČÚZK and Mapy.com from the container. Phone app: the help pages
list plugins for web chat, the desktop Chat tab and Cowork, and skills need code execution, which the
phone app has; none says uploaded skills or plugins show up on the phone — test on a device.

---

## 8. Decision log

| Date | Decision |
|---|---|
| 10. 12. 2026 | Build a Czech realtor plugin for Claude Code on the model of OpenAI's realtor plugin; virtual staging out |
| 10. 12. 2026 | Build first: `pruzkum-trhu`, `styl`, `slovnik`, the property folder (done in #1) |
| 10. 12. 2026 | Port our three earlier skills on top of `pruzkum-trhu`; `ocenit-nemovitost` owns the one valuation method (done in #2) |
| 10. 12. 2026 | Czech skill names; one folder per property, read first and saved back |
| 10. 12. 2026 | No lawyer review gate; how skills speak about the law (principle 8) |
| 10. 12. 2026 | `napsat-inzerat` before photo work, no VisuGenie dependency |
| 10. 12. 2026 | Plugin named Airealitniakademie Makléř (`airealitniakademie-makler`) in the repo (#2) |
| 11. 12. 2026 | **Focus on organisational work.** Marketing materials, the property site and photo / video / floor-plan work are parked until they run through the VisuGenie service and MCP |
| 11. 12. 2026 | **CRM accepted** (PR #5); where it runs and its backend structure stay open |
| 11. 12. 2026 | `asistentka` takes over lead replies; the separate `odpovedi-zajemcum` skill is dropped |
| 11. 12. 2026 | This ROADMAP.md is the single guiding document while building; deleted before publishing |
| 11. 12. 2026 | PR #5 merged into main together with this roadmap and the four review fixes ([4.2](#42-done-wave-2a--asistentka-pr-5)) |
| 11. 12. 2026 | Research report and notes added under `docs/research/`; flat layout kept, dev docs removed before sharing |
| 11. 12. 2026 | **Data in Google Drive, reachable from phone and computer** ([3.7](#37-requirement-the-data-lives-in-google-drive)); first planned as computer sync + phone connector, replaced the same day by the required connector (below) |
| 11. 12. 2026 | Designed from scratch: built skills and layouts may be rewritten until the owner says otherwise |
| 11. 12. 2026 | **Main target is the Claude app** (computer and phone); Claude Code is for building and testing. Every script runs in the app's cloud container ([3.6](#36-where-it-runs)) |
| 11. 12. 2026 | **Install through Add marketplace** in the Claude app from this repository (`macmorn/airealitniakademie-makler`); Claude Code commands only for developers |
| 11. 12. 2026 | Skills work on Drive through a working copy in the container and a save step after every output (PR #8) |
| 11. 12. 2026 | **Google Drive connector required**; skills reach the files only through it, so storage, sync, backup and phone access come from Drive ([3.7](#37-requirement-the-data-lives-in-google-drive)) |
| 16. 12. 2026 | **`marketingove-materialy` built on the VisuGenie MCP**: photos always first (upload all, select, order, edit), then floor plan, video, posts, site. Virtual staging allowed only labelled as a visualisation with the original beside it (replaces "virtual staging out" of 10. 12.). Confirmed by Anton; the skill asks up front: as-is with cleaned photos, or with staging views |
| 16. 12. 2026 | VisuGenie project named by the address, not the folder name, because sites and posts read it and the client's surname must not leak |
| 16. 12. 2026 | Live test: "make a floor plan from this image" didn't trigger a skill. Descriptions rewritten with everyday Czech and English trigger words, and a thin `pudorys` skill added as its own entry point |

| 18. 12. 2026 | **Skill hierarchy:** `zacit` as the one entry and onboarding, seven phases plus an ongoing news skill ([3.8](#38-skill-hierarchy-one-entry-seven-phases-agreed-direction-18-12-2026)) |
| 18. 12. 2026 | **Credits as a budget per property:** estimated from asset bundles, approved once, spent freely, more asked for when used up |
| 18. 12. 2026 | **Tone is a choice:** learned from 2–3 of the realtor's past listings and saved in `makler.md` (and memory), or picked for the property's audience; portal rules still apply |
| 18. 12. 2026 | **Video v1 = VisuGenie only** (walkthrough tools, 16:9 and 9:16); no FFmpeg; complex video later via a code environment and an external video skill, HeyGen next iteration |
| 18. 12. 2026 | **Agency software APIs excluded for now** (Realman, Poski, Realitní Správce) |
| 18. 12. 2026 | **Feedback inbox is v1 core:** `send_feedback` connector tool, Django admin inbox, offered by every skill after a yes, no client data ([5.12](#512-feedback-inbox--wishes-missing-features-and-issues-v1-core)) |
| 19. 12. 2026 | **After the pilot:** news carousel (`obsah-na-site`), SMS gateway (v1 drafts text to copy), real portal integration (v1 `inzerce` = ready listing package) |
| 19. 12. 2026 | **Branches:** structural changes go through `feature/<topic>` branches and pull requests into `main`; `main` is what realtors install ([CONTRIBUTING.md](CONTRIBUTING.md)) |
| 18. 12. 2026 | **CRM:** artifact in v1, VisuGenie CRM and Sreality export designed for v2 ([7.1](#71-crm-backend-v1-decided-v2-to-design)) |

---

## 9. Background material

- **[docs/research/](docs/research/)**: research report "Czech realtor practice for AI skills"
  (10. 12. 2026) — law, training standard PK 66-042-M, portals, deals, per-skill "what to encode"
  tables, questions for lawyers and pilots — with its five evidence notes in `docs/research/notes/`.
  Sections 5.8–5.10 draw on it.
- Kept outside this repo by Anton: the audit of OpenAI's realtor plugin for the Czech market and an
  extracted copy of that plugin (no licence; reference only, never copied), and the three original
  skills before porting.

Free Czech sources the skills cite (paraphrase and link): zakonyprolidi.cz for 39/2020, 89/2012,
256/2013, 90/2012, 406/2000, 480/2004, 634/1992; MMR recommendation on adverts (2022); ČAK escrow sheet
(2025); ARK ČR Etický kodex; Sreality import spec v3.0.0 and Pravidla inzerce.
