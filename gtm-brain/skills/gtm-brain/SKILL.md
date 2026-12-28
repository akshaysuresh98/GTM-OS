---
name: gtm-brain
description: "Use when marketing, sales, success and their agents each keep their own notes and need one record: every company under one name and domain, with its owner, stage, signals, people and calls joined, plus the value proposition, competitors, preferences and lessons. Use for 'what do we know about this company' and for setting up that memory. For one sales team use sales-brain; for the company's own facts and rules use company-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# GTM brain

A folder of notes only becomes a brain when the pieces are joined, each agent knows which files to read before it acts, and someone keeps it current. This one is built around those three things.

**Use another skill when:** Which memory to pick: one team that sells, sales-brain; account pages for named accounts, abm-brain; several teams who need one record of every company, gtm-brain; an assistant for each teammate, team-os-brain; the company's facts, owners and rules for any agent, company-brain.

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which system is the source of truth for companies and owners?
2. Who owns the value proposition and the competitor notes?
3. Where do agents answer questions (chat, CRM), and who approves their messages?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Outreach agent | on request or per signal | a person to approve |
| Ops agent | on request | the person who asked |
| Upkeep | Friday | a person: proposed brain changes |

## Role rules
### Outreach agent
- Reads the account's whole history before writing; uses the one-line value proposition; drafts only.

### Ops agent
- Answers where a deal stands from the files, naming the file and date behind each fact; says plainly when the brain doesn't know.

### Upkeep
- Checks every file uses the same company name and domain as `accounts/companies.csv`; adds lessons with the evidence; logs which skills were used and for what.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled brain folder, with one spelling and one domain per company everywhere.
- Answers to "where does this stand" with the file and date behind each fact, and what nobody knows. `examples/what-we-know.md` is a finished one.
- Every Friday: name clashes, unlinked rows, old facts and new lessons, waiting for a yes.

## If something is missing
- No domain for a company: find it on the company's own site before adding a row. No row without one.
- Two spellings of one company: keep the one on the CRM record, list the other as "also written", and fix the files that use it.
- The brain doesn't hold the answer: say "not in the brain" and name who would know.
- The CRM and the brain disagree on owner or stage: the CRM wins. Fix the file.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS"   # a first email: who is writing, and a way to say no
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind gtm --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind gtm --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/what-we-know.md`: an answer built from several files, and the outreach draft that followed. Made up.
- `scripts/`: `brain_scaffold.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists options.
