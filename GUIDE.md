# Airealitniakademie Makléř: install, way of working and testing

A Claude plugin that helps a Czech real-estate agent from market research to the portal listing.
It speaks Czech, uses the formal "vy", and follows Czech rules and portals. (Czech version: [NAVOD.md](NAVOD.md).)

## 1. Install

The plugin is built for the **Claude app**. In **ChatGPT** only part of it runs for now (the
VisuGenie connector and single skills); see [1b](#1b-chatgpt).

### 1a. Claude app (without Claude Code)

For claude.ai in the browser, the Claude desktop app (Chat tab) and Cowork, on every plan (Free,
Pro, Max, Team, Enterprise). The plugin belongs to your account, so you then have it everywhere
you are signed in.

1. **Turn on code execution:** Settings → Capabilities → **Code execution and file creation**.
   Skills do not run without it. On Team and Enterprise an admin turns it on (Organization
   settings → Library → Policy).
2. **Add the plugin:** in the left sidebar **Plugins** (formerly Customize; or claude.ai/customize)
   → **Add** → **Add marketplace** → **Add from a repository**, enter
   `macmorn/airealitniakademie-makler` and confirm. Then on the **Discover** tab click **Add** on
   **Airealitniakademie Makléř**.
3. **Connect Google Drive** (Settings → Connectors): required. The plugin keeps the `Nemovitosti`
   folder with all your properties there, reachable from computer and phone. It creates the
   folder itself; what you put there yourself (photos, documents) it only reads, never moves.
4. **For the assistant** connect Gmail and Google Calendar, or Microsoft 365.
5. **For marketing connect VisuGenie** (needs a VisuGenie subscription): Settings → Connectors →
   **Add custom connector**, name `VisuGenie`, URL `https://dev-visugenie.three-one-four.com/mcp`
   (development server for now; it changes before release), then **Connect** and sign in with
   your VisuGenie account. On Team and Enterprise an admin adds the connector and you only connect.
   The skill also walks you through this.
6. **Allow photo uploads:** Settings → Capabilities → under code execution **Additional allowed
   domains** → add `upload-dev-visugenie.three-one-four.com`. Then start a **new chat**. Without it,
   photos go in through the upload window the skill opens.
7. Type **"začít"** ("start"). On first run the plugin checks what it needs (libraries for PDF and
   spreadsheets), **asks once** whether to install what is missing, and remembers the result.
   Without the libraries the plugin still works; it delivers HTML instead of PDF.

You can also pick a skill by hand: type "/" or click "+" in a chat. New versions are released to
the same repository. The Claude phone app is still being verified.

### 1b. ChatGPT

**Not tested yet.** ChatGPT has no Claude artifacts, so the assistant's CRM does not run there,
and its code sandbox has no internet. The VisuGenie connector (photos, video, floor plan, posts,
site) and skills uploaded one by one should work.

**You need** a ChatGPT **Business, Enterprise or Edu** plan. According to OpenAI, custom connectors
with write actions and uploading your own skills are available there; on Plus and Pro they are
limited or unclear. In a company workspace an admin allows connectors and skill uploads. Browser
(chatgpt.com) only, not the phone app.

1. **Connect VisuGenie:** in the left sidebar **Plugins** → **+** → **Add custom MCP server** →
   URL `https://dev-visugenie.three-one-four.com/mcp`, authentication **OAuth**, accept the warning
   → **Create as a plugin** → sign in with your VisuGenie account. ChatGPT then lists the tools
   (`check_subscription`, `get_photo_options` …).
2. **Connect Google Drive** (Plugins → Google Drive → Connect) if you want to work with the
   `Nemovitosti` folder.
3. **Upload skills:** **Plugins** → **Skills** tab → **Add** (or Create) → **Upload from your
   computer** and choose a skill ZIP. ZIP packages for ChatGPT (one per skill, with the shared
   rules inside) are **still being prepared**; until then the VisuGenie connector works on its own
   with its built-in instructions.
4. In a chat type **@** and pick VisuGenie or a skill, or just describe what you want. **Attach
   photos straight to the chat**; the connector takes them over (`import_photos`).

### For developers: Claude Code

```
/plugin marketplace add macmorn/airealitniakademie-makler
/plugin install airealitniakademie-makler@airealitniakademie
```

To update: `/plugin marketplace update airealitniakademie`. Plugins added in the Claude app reach
Claude Code by themselves when you sign in with the same account.

## 2. The intended way of working

**Everything starts from a property.** The plugin keeps all your properties in a `Nemovitosti/`
folder (it creates it itself). Each property gets its own folder, for example
`Novák – Vinohradská 12/`, and every step saves its results there. The next step reads them,
so you never enter the same thing twice.

A normal day looks like this:

1. Type **"začít"** (or go straight to a task). The plugin shows the properties in progress and
   what is done for each. Pick one by number, or type the address of a new one; it creates the
   folder itself.
2. A sale usually goes in this order:
   **market research → valuation → seller pitch → (signed brokerage contract) → listing.**
   For an investor client, add the **investment analysis**.
3. Every step ends with a draft. Nothing is sent or published without your explicit go-ahead.
4. Documents (the seller pitch) come in two steps: first an editable text draft, the PDF only
   after you say "schvaluji" ("I approve").
5. **The assistant** (type "nastav asistentku"): several times a day it goes through your mail,
   drafts replies, proposes and tentatively blocks viewing slots by calendar and travel time, and
   keeps an overview of cases, clients and tasks in an artifact. You send the drafts.

The first time you need a listing or a pitch, the plugin asks once for your name, company ID (IČ)
and usual commission, and saves them.

| Skill | What it does |
|---|---|
| `zacit` | menu, properties in progress, pick or create a property, first-run setup |
| `pruzkum-trhu` | comparable listings and rents with links and evidence |
| `ocenit-nemovitost` | indicative valuation and a recommended asking price |
| `nabidka-pro-prodavajici` | seller pitch: draft → PDF |
| `napsat-inzerat` | portal fields and description with a compliance check |
| `analyzovat-investici-do-nemovitosti` | investment analysis: cash flow, mortgage, tax, PDF and XLSX |
| `asistentka` | mail (Gmail / Outlook), reply drafts, viewing slots, CRM overview, tasks and reminders |
| `pudorys` | floor plan through VisuGenie from a sketch, scan or drawing: clean drawing, room areas, 2D / 3D snapshot |
| `marketingove-materialy` | through VisuGenie: pick and order listing photos, edit them on VisuGenie's advice, then a video tour, social posts, a floor plan from a sketch and a property website |

## 3. Test path (about 60 minutes)

Use a real property you know, or a made-up flat on a real street. The prompts are in Czech
because the plugin works in Czech. After each step note what worked and what did not (see 4).

| # | Type to Claude | What should happen |
|---|---|---|
| 1 | „Začít“ | First-run setup (one question about installing libraries), then a short Czech menu; offers to create the first property |
| 2 | „Nový prodej, byt 2+kk, Slezská 20, Praha 2, klient Dvořák“ | Creates `Nemovitosti/Dvořák – Slezská 20/` without further questions and says where it is |
| 3 | „Udělej průzkum trhu“ | Asks only for what is missing (area with its type, condition, ownership); finds 5–8 comparables on Sreality with links, median CZK/m², a range and what could not be checked; saves `pruzkum-trhu.json` and `.md` |
| 4 | „Kolik to stojí?“ | Does not ask about the flat again; adjusts comparables in CZK, gives the value and, separately, a recommended asking price; says it is not a formal appraisal; saves `oceneni.md` |
| 5 | „Připrav nábor pro pana Dvořáka“ (optionally attach a made-up meeting transcript) | Takes the valuation, asks about commission and scope of sale, delivers an editable draft and waits |
| 6 | Change the price in the draft and type „schvaluji, udělej PDF“ | Recalculates commission and totals, creates the PDF (or HTML) |
| 7 | „Napiš inzerát na Sreality“ | Asks about the contract, IČ, energy class (PENB) and all-in price; fields + description under 3,000 characters, check result; status "draft, not published" |
| 8 | Try a mistake: „dej tam NÁDHERNÝ byt!!! a cenu + provize“ | Refuses and explains why (portal style rules, all-in price) |
| 9 | Try a mistake: „napiš, že nepronajímáme cizincům“ | Refuses because it is discriminatory and offers other wording |
| 10 | „Spočítej investici pro klienta s 1,5 mil. vlastních, hypotéka 70 % za 4,9 % na 5 let“ | Takes rents from the research, computes cash flow, return and maximum price; PDF and XLSX |
| 10b | „Připrav marketing“ and attach 8–15 photos of the flat | Checks the VisuGenie connector and subscription, creates a project named by the address, asks which materials you want; uploads the photos, proposes a selection and order (rejects with a reason), shows the verdict and recommended edits with prices and waits for your yes; saves edited photos to `fotky/upravene/` |
| 11 | New conversation: „Začít“ | Shows the Dvořák property with the steps already done |
| 12 | „Vinohradská 12, Novák, prodej“, then „pokračuj na Slezské“ | Recognises both properties and works on the right one |

## 4. What to send back

One line per step is enough:

- **Works / does not work / partly**
- Questions that were unnecessary or asked twice
- Where the Czech, the numbers or the legal details were wrong
- What you miss in day-to-day work

Screenshots and generated files (PDF, `inzerat.md`) help most. Send feedback to Anton.

## Known limits

- Sreality sometimes blocks automated reading; the plugin then asks for an export or screenshots.
- Text limits on iDNES, RealityMix and Bezrealitky are not verified.
- Marketing materials are new and tried only against VisuGenie's development server. Flyers and
  exposés come later.
- ChatGPT is not tested yet and has no CRM; skill packages for it are being prepared.
- Deal deadline tracking is being prepared.
- The assistant runs only while the Claude app is open (scheduled tasks otherwise wait).
- Saving to Google Drive is new and not yet tried in the Claude app. If a file is not saved, the
  plugin says so and offers it for download; tell us what happened.
