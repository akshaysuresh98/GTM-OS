---
name: abm-brain
description: "Use when a team doing account-based marketing needs one shared memory: tier rules, won and lost deals with reasons, buying groups, which account pages were sent and who opened or passed them on, call questions, sourced numbers for the calculator, and which signals led to meetings. Sets up the folder and the agents that read it. To run the steps (briefs, pages, touches, proposals) use abm-account-desk; for general sales memory use sales-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# ABM brain

Research used to make account-based work expensive, so it was kept for a handful of accounts. Agents now handle that research, provided they keep what the team has already found out. This brain is that memory, shared by people and agents, and it learns which signals are worth acting on.

**Use another skill when:** you want the steps rather than the memory (abm-account-desk). Which memory to pick: one team that sells, sales-brain; account pages for named accounts, abm-brain; several teams who need one record of every company, gtm-brain; an assistant for each teammate, team-os-brain; the company's facts, owners and rules for any agent, company-brain.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What deal size and headcount put an account in tier one, two or three?
2. Which CRM or sheet holds won and lost deals, and does each have a reason?
3. Which page tool tracks opens per account, and can it see new visitors at the same company?
4. Who reviews pages and approves the two touches?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Intent reader | Monday morning | brief writer: the accounts with a live reason |
| Brief writer | per account picked | page writer |
| Page writer | per brief | a person to review |
| Upkeep | Friday | a person: proposed brain changes |

## Role rules
### Intent reader
- Starts from the tier rules in `accounts/tiers.md`, then keeps only accounts with a dated signal and its link.
- Reads `signals/signal-yield.csv` first and drops signals the team has stopped acting on.

### Brief writer
- Buying group, this year's goals in the company's own words, and how the offer maps to them, each fact linked.
- Lists what is unknown rather than guessing it.

### Page writer
- One page per account with a value calculator built on real customer results; every assumption visible.
- Drafts the two touches (a short heads-up message, then the email with the page) and stops for review.

### Upkeep
- Adds new deals, calls and page activity with dates; traces each new meeting to its starting signal; proposes signals to stop acting on.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled brain folder, with what is still empty listed and an owner for each gap.
- Every Monday: three to five accounts with a live reason, link and date, and the ones that were close. `examples/monday-intent-read.md` is a finished one.
- Every Friday: proposed changes with their source, waiting for a yes.

## If something is missing
- Won and lost deals have no reasons: ask the owner of the last ten for one sentence each before anything else. It is the file a website can't replace.
- Fewer than ten accounts acted on per signal: the yield check says "too few to judge". Keep the signal.
- A fact has no source or date: it goes in marked "assumed", never as known.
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
python3 scripts/brain_scaffold.py check --kind abm --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/account_engagement.py heat --events examples/abm-events.csv --today 2026-12-21       # exit 1: two accounts are warm, one went cold
python3 scripts/account_engagement.py forwards --sent examples/abm-sent.csv --visits examples/abm-visits.csv   # exit 1: a page was passed on
python3 scripts/account_engagement.py signals --acted examples/signal-yield.csv                    # exit 1: one signal never led to a meeting
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Put a calculator result on a page that isn't built from real customer results.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind abm --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a Monday read, engagement exports and a signal record. All made up.
- `scripts/`: `brain_scaffold.py`, `account_engagement.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
