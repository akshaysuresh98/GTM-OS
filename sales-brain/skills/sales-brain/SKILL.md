---
name: sales-brain
description: "Use when a sales team wants agents to know the business before they find buyers or write: a shared folder for the ICP, offer and approved proof, people in a deal, accounts, call notes in buyers' words, objections with answers, pipeline, voice and competitors, plus a finder and a researcher that read it. To teach it from a website in four messages use team-memory-onboarding; for account pages use abm-brain; for several teams use gtm-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Sales brain

A model in an empty chat knows nothing about your business, so every draft starts generic. This brain gives the finder and the researcher the same memory the team has: who buys, what they said, what they push back on and how you write.

**Use another skill when:** you're starting from nothing and want it taught from the website first (team-memory-onboarding). Which memory to pick: one team that sells, sales-brain; account pages for named accounts, abm-brain; several teams who need one record of every company, gtm-brain; an assistant for each teammate, team-os-brain; the company's facts, owners and rules for any agent, company-brain.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who do you sell to, and who do you turn away?
2. Where are call notes and won/lost reasons kept today?
3. Which signals mean a buyer may be ready this week?
4. Who approves outreach, and where?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Finder | weekday mornings | researcher: people with a dated signal |
| Researcher | per person found | a person: research note and draft |
| Upkeep | Friday | a person: proposed brain changes |

## Role rules
### Finder
- Keeps only people at companies that match the ICP, with a signal that has a link and a date; skips customers, open deals and the never-contact list.

### Researcher
- Reads past calls, objections, `offer/offer.md` and the voice file before drafting; every fact linked; drafts follow `voice/voice.md`, use only proof from `offer/offer.md`, and pass the draft gate before review.

### Upkeep
- Adds new calls and objections in buyers' words, moves deals in the pipeline file, and flags facts older than 90 days.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled brain folder, with what is still empty listed and an owner for each gap.
- Each weekday: people with a dated reason, a research note and one draft each, waiting for a yes. `examples/research-and-draft.md` is a finished one.
- Every Friday: proposed changes with their source, waiting for a yes.

## If something is missing
- No call notes: ask for three recordings or half an hour with the best rep. Without buyers' words the drafts stay generic.
- An objection has no answer with proof: leave the answer blank and flag it. Don't write a clever one.
- The voice file has no real message that worked: ask for one before the first draft.
- Two files disagree: list both with dates and ask. Don't pick one.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS"   # a first email: who is writing, and a way to say no
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--today` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind sales --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/draft_gate.py check examples/first-email.txt --type first-email --proof examples/proof.md
python3 scripts/deal_risk.py risk examples/open-deals.csv --today 2026-12-12
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind sales --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a research note with its draft, approved proof and a deal export. All made up.
- `scripts/`: `brain_scaffold.py`, `draft_gate.py` (uses `slop_check.py`), `deal_risk.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
