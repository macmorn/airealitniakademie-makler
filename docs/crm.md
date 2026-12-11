# The assistant's CRM: how it works

The CRM is the realtor's overview of cases (deals), clients, viewings, tasks and what the
assistant (`skills/asistentka`) did. It is a private artifact page on claude.ai, in the
realtor's own Claude account. Property documents stay in the `Nemovitosti/` folder on the
realtor's computer, and the CRM links to them by the folder name.

- Page template: [`skills/asistentka/assets/crm.html`](../skills/asistentka/assets/crm.html)
- Data contract for the skill (Czech):
  [`skills/asistentka/references/crm.md`](../skills/asistentka/references/crm.md). This is
  the source of truth for field names. This document explains it.
- Open backend questions: [ROADMAP 7.1](../ROADMAP.md#71-crm-backend-open)

## 1. How it fits together

```
 mail + calendar ──► assistant run (2–3× a day or on request) ──► artifact database
                     (Claude, using the asistentka skill)                 │
                                                                          ▼
 realtor ◄──────────────────────────────── CRM page on claude.ai (live view + small edits)
```

- **Storage.** The page uses the artifact database (`claude.use("db")`). The data is
  documents grouped in collections, such as `klienti/k_jan-novak-seznam-cz`.
- **Two writers.**
  - The **assistant** writes during its runs with the `db_get`, `db_list`, `db_query` and
    `db_write` tools.
  - The **realtor** writes from the page, but only the edits listed in
    [section 3](#3-what-the-realtor-can-change-on-the-page).
- **Live view.** The page subscribes to every collection (`onSnapshot`). What the assistant
  writes appears without a reload. The header shows `Aktuální · 14:05` (up to date as of
  that time) or an error.
- **Created once, at setup.** Step 10 of `references/nastaveni.md` does this:
  1. copies the template to `Nemovitosti/.asistentka/crm.html`;
  2. publishes the copy as "Asistentka – <realtor's name>";
  3. declares the `db` and `user` capabilities;
  4. writes the starting `stav/beh` document.

  The artifact slug is stored in `Nemovitosti/asistentka.md`.

## 2. The page, tab by tab

The page is in Czech. Tab names are shown here with a translation.

### Dnes (Today)

This tab is built from the single `souhrn/dnes` document, which every run overwrites. Its
sections, top to bottom:

| Section | Content |
|---|---|
| Problémy (Problems) | Run errors, for example a disconnected mail connector. Shown only when there are any. |
| Připomínky (Reminders) | What slipped, sorted by urgency. Each has a suggested next step and a link. Red border = 1 (urgent), orange = 2, grey = 3. |
| Koncepty ke schválení v poště (Drafts to approve in your mailbox) | Reply drafts the assistant created: recipient, subject, property and a link to the draft. The realtor reviews and sends them from the mailbox. |
| Čeká na vaše rozhodnutí (Waiting for your decision) | Questions only the realtor can answer, such as "New case? Plzeňská 210 – type ‘založ’ (create)". |
| K přiřazení (To assign) | Messages the assistant could not match to exactly one property. It never guesses. |
| Prohlídky dnes a zítra (Viewings today and tomorrow) | Tentative and confirmed viewings for today and tomorrow, taken live from `prohlidky`. |

Before the first run, the tab says the assistant has not run yet.

### Zakázky (Cases)

This is a kanban board with one column per phase, in this order:

| id | Column | Meaning |
|---|---|---|
| `nabor` | Nábor | acquisition: winning the owner |
| `smlouva` | Podpis smlouvy | signing the brokerage contract |
| `priprava` | Příprava | preparation: documents, photos, price |
| `inzerce` | Inzerce a prohlídky | listed, viewings running |
| `rezervace` | Rezervace | reservation |
| `prevod` | Kupní smlouva a převod | purchase contract and transfer |
| `uzavreno` | Uzavřeno | closed |

A case with no phase shows under Nábor. Each card shows:
- the address, price and owner;
- counts of viewing requests, viewings (cancelled ones excluded) and open tasks;
- the date of the last activity;
- a **"návrh: <phase>"** badge when the assistant suggests a new phase.

Clicking a card opens its detail:
- a suggested phase, with **Potvrdit** (accept) and **Ponechat** (keep current);
- editable price and phase;
- open tasks;
- the communication history.

### Klienti (Clients)

A table sorted by name. Each row shows:
- the client's roles: zájemce (prospect), vlastník (owner), kupující (buyer), nájemce (tenant);
- contact details;
- a short note of what they are looking for;
- the latest communication, as a one-sentence summary.

Clicking a row lets the realtor edit the name, e-mail, phone, interest and notes. It also
shows the full communication history: date, direction (← in, → out), summary and a link to
the mailbox.

### Prohlídky (Viewings)

- **Příštích 14 dní (Next 14 days):** tentative and confirmed viewings, grouped by day. Each
  shows its status and the travel time to it.
- **Chybí zpětná vazba (Feedback missing):** viewings that have ended but have no feedback.

Clicking a viewing opens a feedback field.

### Úkoly (Tasks)

- A form to add a task: name, optional due date, optional case.
- A filter by case, and a checkbox to show finished tasks.
- Each task has a checkbox that marks it done or reopens it.
- Overdue tasks have a red border.
- **"připraveno, zkontrolujte"** (prepared, please check) marks tasks the assistant prepared
  itself. The line below says what it prepared and where, for example
  `doklady/2026-12-09 PENB.pdf`.

Tasks are sorted by due date. Tasks with no due date come last.

### Deník (Log)

The assistant's runs, newest first. Each run shows:
- its type: ranní (morning, the day's first full run), průběžný (follow-up run during the
  day), ruční (manual, started by the realtor), import;
- how many messages it processed and how many drafts it created;
- one line per change;
- any errors, marked ⚠.

## 3. What the realtor can change on the page

| Action | What is written |
|---|---|
| Accept a suggested phase | `faze = navrh_faze`, `navrh_faze = null` |
| Keep the current phase | `navrh_faze = null` |
| Change the phase by hand | `faze`. It also clears `navrh_faze`. |
| Change the price | `cena`, and `cena` is added to `upraveno_maklerem` |
| Edit a client | the changed fields, which are added to `upraveno_maklerem` |
| Add viewing feedback | `zpetna_vazba`, which is added to `upraveno_maklerem` |
| Add a task | a new `ukoly/u_<local time>_m` with `zdroj: "makler"` and `nazev`, `termin`, `stav` already listed in `upraveno_maklerem` |
| Tick a task done or open | `stav`, which is added to `upraveno_maklerem` |

Everything else on the page is read-only. Drafts are sent from the mailbox, never from the
CRM.

## 4. Rules both sides keep

1. **The phase belongs to the realtor.** The assistant never changes `faze` on an existing
   case. It writes `navrh_faze` (suggested phase), and the realtor accepts it on the page.
   The only exception is a new case, when the realtor has said "založ" (create). Then the
   assistant sets the starting phase.
2. **Hand edits win.** Every field the realtor changed is listed in `upraveno_maklerem`
   (edited by the realtor). The assistant never overwrites those fields. If it thinks one
   should change, it puts a suggestion in the day's summary.
3. **No full e-mails.** `komunikace` holds a one-sentence `shrnuti` (summary) and a link to
   the message, never the body.
4. **Every record says where it came from.** `zdroj` is one of:
   - `email:<message id>`
   - `makler` (the realtor)
   - `import`
   - `asistentka` (the assistant)
5. **Read before write.** Updating an existing document needs the `ifVersion` from the last
   read. On a version conflict the assistant reads the document again, merges, and retries.
   It sends one `db_write` at a time, with at most 50 operations.
6. **Times carry the Prague offset**, for example `2026-12-11T16:00:00+01:00`, never `Z`.
   Sorting and queries compare the text. Due dates (`termin`) are plain `YYYY-MM-DD`.
7. **Ids are predictable**, so a run that repeats does not create duplicates. They use
   lowercase letters, digits, `-` and `_`, and are at most 100 characters.

| Collection | Id pattern | Example |
|---|---|---|
| `nemovitosti` | `n_` + street and number | `n_vinohradska-12` |
| `klienti` | `k_` + e-mail with `@` and `.` replaced by `-` | `k_jan-novak-seznam-cz` |
| `komunikace` | `m_` + the mail connector's message id | `m_18c2f…` |
| `prohlidky` | `p_` + property + start + client | `p_vinohradska-12_20261211-1600_jan-novak-seznam-cz` |
| `ukoly` | `u_` + creation time + sequence; `_m` when the realtor created it | `u_20261210-071500_1` |
| `behy` | `b_` + run start | `b_20261211-0700` |

The existence of `komunikace/m_<id>` means that message has been processed. This is how
the assistant skips mail it has already handled.

## 5. Data model

| Collection | One document is | Main fields |
|---|---|---|
| `nemovitosti` | a case (property) | `adresa`, `druh` (prodej = sale / pronajem = rental), `typ`, `dispozice`, `cena` (CZK; monthly rent for rentals), `faze`, `navrh_faze`, `vlastnik_id`, `slozka` (folder in `Nemovitosti/`), `inzeraty` (portal listings), `misto` (RÚIAN coordinates), `posledni_aktivita` |
| `klienti` | a person | `jmeno`, `email`, `telefon`, `role[]`, `zajem`, `nemovitosti[]`, `poznamky`, `vytvoreno` |
| `komunikace` | one e-mail, incoming or sent | `klient_id`, `nemovitost_id`, `smer`, `datum`, `predmet`, `vlakno_id`, `zprava_id`, `odkaz`, `kategorie`, `shrnuti`, `koncept` (`ceka` = a draft is waiting / `zadny` = none), `ceka_na_klienta` |
| `prohlidky` | a viewing slot | `nemovitost_id`, `klient_id`, `zacatek`, `konec`, `stav` (`navrzeno` proposed, `predbezne` tentative, `potvrzeno` confirmed, `probehlo` done, `zruseno` cancelled), `skupina` (alternative slots for one request), `udalost_id` (calendar event), `platnost_do` (hold expiry), `dojezd_min`, `zpetna_vazba` |
| `ukoly` | a task | `nazev`, `termin`, `nemovitost_id`, `klient_id`, `stav` (`otevreny` open, `pripraveno` prepared, `hotovo` done), `pripraveno` (what was prepared and where), `vytvoreno` |
| `behy` | one assistant run | `zacatek`, `konec`, `typ`, `zpracovano`, `koncepty`, `zmeny[]`, `chyby[]` |
| `souhrn/dnes` | the day's summary (single document) | `vytvoreno`, `posledni_beh`, `pripominky[]`, `koncepty[]`, `k_prirazeni[]`, `k_rozhodnuti[]`, `chyby[]` |
| `stav/beh` | run bookkeeping (single document) | `posledni_beh` (read mail from here next time), `posledni_uplny` (date of the last full run) |

Every record also carries `zdroj` and, where the realtor can edit it, `upraveno_maklerem`.

## 6. What a run does to the CRM

See [`skills/asistentka/references/beh.md`](../skills/asistentka/references/beh.md) for the
full procedure. In short:

1. **Load state.** Read `stav/beh`, all cases, clients, viewings and tasks, and the last
   30 days of communication.
2. **Sort the mail** since the last run, in this order: confirmations, cancellations and
   reschedules first, then viewing requests, then the rest. For each message:
   - match it to a property: by listing number, then address, then thread; never guess;
   - find or create the client;
   - write `komunikace/m_<id>`.
3. **Draft replies** in the mailbox and set `koncept: "ceka"`. Viewing requests get slots
   and tentative calendar holds, stored as `prohlidky` with `stav: "predbezne"`.
4. **Read sent mail** to see what the realtor answered.
5. **Check reminders and tasks.** Fill in what the assistant can prepare itself and mark
   those tasks `pripraveno`. Set `navrh_faze` where the evidence supports a new phase.
6. **Write a `behy` record** and overwrite `souhrn/dnes`. Update `stav/beh`.

If mail or the calendar is unavailable, the run writes the error to `souhrn/dnes` and
`behy`. It leaves `posledni_beh` unchanged, so no mail is skipped, and stops.

## 7. Privacy and access

- The artifact is **private to the realtor's Claude account**. Anyone the link is shared
  with sees client names, e-mails and phone numbers. Only the realtor can share it, and
  setup warns about this.
- The realtor is the controller of the client data. Store only what a case needs. On a
  client's request, help find, export and delete their records (`references/pravidla.md`).
- The page needs the realtor signed in to claude.ai. Signed out, it says so instead of
  showing data.

## 8. Limits

- The page loads the latest 500 communication records and the last 50 runs. The other
  collections load in full.
- Runs happen only while the Claude app is open. The page itself can be opened at any time
  to view and edit.
- There is no button on the page yet to export or delete a client's data. For now, ask
  Claude to do it.
- Cases are listed in two places: the folder registry `nemovitosti.json` and the CRM's
  `nemovitosti`. They are linked by `slozka`. Keeping the two in step is an open point
  ([ROADMAP 7.1](../ROADMAP.md#71-crm-backend-open)).
