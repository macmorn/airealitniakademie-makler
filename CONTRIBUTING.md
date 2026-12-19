# Working on Airealitniakademie Makléř

This file is for the people (and Claude sessions) building the plugin. Realtors read
[README.md](README.md), [NAVOD.md](NAVOD.md) and [GUIDE.md](GUIDE.md).

## The two documents to read first

1. **[ROADMAP.md](ROADMAP.md)** is the single guiding document: goal, principles, structure,
   the skill hierarchy (3.8), roadmap (4), specs per skill (5), definition of done (6), open
   questions (7) and the decision log (8). Every change that touches a skill updates it in the
   same pull request.
2. **[references/pravidla.md](references/pravidla.md)** and the other files in `references/`
   are shared by every skill. Read them before writing skill text.

## How the pack is built

- **One entry, seven phases.** `zacit` starts and routes, then one or more small skills per phase:
  win the listing, take it on, market it, publish it, sell it, close, aftercare, plus an ongoing
  news skill (ROADMAP 3.8).
- **Skills hand over through files, not through each other.** Every skill finds the property
  folder, reads it, asks only for what is missing and writes its result back
  (`references/slozka.md`). Data that several skills share has one contract file
  (`skills/asistentka/references/crm.md` for the CRM).
- **VisuGenie does all photo, video, floor plan, post and site work** through its connector (MCP).
  The skills never draw, edit or cut media themselves.
- **Scripts calculate, the model talks.** Every number comes from a tested Python script.

## Branches and pull requests

`main` is what realtors install (the marketplace reads this repository), so treat every push to
`main` as a release.

| Change | Where it goes |
|---|---|
| **Structure:** a new skill, a skill split, merged or renamed, files moved, a change to `references/`, the folder layout (`slozka.md`), the CRM contract, how a skill uses the VisuGenie connector, a new phase | A feature branch `feature/<topic>` and a pull request into `main` |
| **Behaviour inside one skill:** new steps, changed rules, new script logic | A feature branch and a pull request, unless the owner asks for it straight on `main` |
| **Small fixes:** typos, wording, a broken link, a test that only adds coverage | Straight to `main` by a maintainer, or a pull request |

- One topic per branch. Name it after the work (`feature/feedback-inbox`, `feature/inzerce`).
- The pull request says what changes for the realtor, updates ROADMAP (status, specs, decision
  log) and bumps the version in `.claude-plugin/plugin.json` when skill behaviour changes.
- Run the tests (below) and `claude plugin validate .` before asking for review.
- The owner (`macmorn`) reviews and merges. Claude sessions work on their own branch and push to
  `main` only when the owner says so.
- Decisions made in a discussion go into the ROADMAP decision log with the date and who decided,
  so nobody has to ask again.

## Writing a skill

The definition of done is ROADMAP section 6. In short:

- Czech skill name, Czech text, vykání, styles from `references/styl.md`; ROADMAP and this file
  stay in English.
- `SKILL.md` starts with "Která nemovitost", reads `pravidla`, `styl` and `slozka`, and saves its
  result with the save step.
- A `description` with everyday Czech and English trigger words; skills trigger on the realtor's
  words, not on our names.
- Paid VisuGenie work runs from the property's credit budget (`marketingove-materialy`, "Rozpočet
  kreditů a souhlas"); nothing is sent, published or paid without the realtor's yes.
- Every skill offers to pass missing features and failures to the team (`pravidla.md`, "Přání a
  chyby pro tým").

## Tests

```bash
for s in zacit pruzkum-trhu ocenit-nemovitost nabidka-pro-prodavajici napsat-inzerat asistentka marketingove-materialy; do
  python3 -m unittest discover -s "skills/$s/scripts"
done
python3 skills/analyzovat-investici-do-nemovitosti/scripts/test_kontrolni.py
```

Try a skill locally with `claude --plugin-dir .`.

## Where user feedback lands

Realtors' wishes and problems reach the team through the VisuGenie connector's `send_feedback`
tool and its admin inbox (ROADMAP 5.12). Triage them into the roadmap: a spec change, a new item
in 4.7, or a decision-log entry.
