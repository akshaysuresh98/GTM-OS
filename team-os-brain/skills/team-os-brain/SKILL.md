---
name: team-os-brain
description: "Use when a small revenue team wants an AI assistant for each teammate (outbound, sales, RevOps, account handover) that share one memory: one context file, deal table, decision log and feed, with written routines for signals, first messages, proposals from call notes, discount approvals, pipeline review, quiet deals, handovers and security questionnaires. For one memory without assistants per person use gtm-brain or sales-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# Team OS brain

Each person gets their own assistant, and every assistant reads and writes the same shared memory, so the next one picks up where the last stopped. A coordinator keeps the feed and the decision log honest.

**Use another skill when:** the team wants a review board and nightly CRM checks (lean-gtm-team). Which memory to pick: one team that sells, sales-brain; account pages for named accounts, abm-brain; several teams who need one record of every company, gtm-brain; an assistant for each teammate, team-os-brain; the company's facts, owners and rules for any agent, company-brain.

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. The ICP, tone, prices and the discount limit?
2. Who approves discounts, proposals and questionnaire answers?
3. Which tools each assistant may read and write (CRM, chat, docs, tickets)?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Coordinator | daily and on hand-offs | each assistant |
| Outbound assistant | weekday mornings | a person to approve |
| Sales assistant | after calls | a person to approve |
| RevOps assistant | Friday | deal owners |
| Handover assistant | when an owner changes | the new owner |

## Role rules
### Coordinator
- Posts what each assistant did to the feed, records decisions with their reason, and stops two assistants working the same deal at once.

### Outbound assistant
- Funding and hiring signals with links and dates (`workflows/signals.md`); first messages drafted for approval (`workflows/first-message.md`).

### Sales assistant
- Proposal drafts from call notes, checked against the price list (`workflows/proposal-from-call.md`); a discount over the limit goes to the approver as one card (`workflows/discount-approval.md`).

### RevOps assistant
- The weekly pipeline review and quiet-deal nudges, each with an owner and one action (`workflows/weekly-pipeline.md`, `workflows/quiet-deals.md`).

### Handover assistant
- A sourced catch-up for the new owner (`workflows/account-handover.md`); security questionnaires answered only from current documents (`workflows/security-questionnaire.md`).

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. The eight routines are in `workflows/`, one short page each. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled shared memory and one page per assistant: what it reads, writes and must ask about.
- Each day: the feed, with what each assistant did and what waits for whom. `examples/one-day.md` is a finished one.
- Approvals as single cards: one decision, one approver, the facts needed to decide.

## If something is missing
- No price list or discount limit: the sales assistant drafts proposals without a price and asks.
- A security question has no current document behind it: leave it open with an owner and a date.
- An assistant can't reach a tool: it says so in the feed. A quiet feed must mean nothing happened.
- Two assistants need the same deal: the coordinator gives it to the one whose step comes first; the other waits.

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
python3 scripts/brain_scaffold.py check --kind team-os --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Approve a discount, or claim a certificate or security control the documents don't show.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind team-os --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one day in the feed with an approval card, and a deal export. All made up.
- `scripts/`: `brain_scaffold.py`, `deal_risk.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
