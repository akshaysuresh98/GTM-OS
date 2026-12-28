---
name: sales-cycle-desk
description: "Use when reps want every step of a deal drafted from the same account facts: lookalikes of best customers, signals, one research note per account, the buying group, first touch and follow-ups, call prep and call insights, objections, a business case, value calculator, proposal or pipeline review. For account pages and tiers use abm-account-desk; for a single call, price or deal check use deal-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Sales cycle desk

Reps lose time rebuilding the same account facts at every step. This desk keeps one research note per account and every later step reads from it, so the follow-up, the business case and the proposal agree with each other.

**Use another skill when:** top accounts get their own page (abm-account-desk), you need just one call prepped or one forecast checked (deal-desk), or you want agents on a daily schedule with a review board (lean-gtm-team).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who are your best customers, and why did they buy?
2. Which signals matter for your product?
3. What can a proposal promise, and who approves discounts?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Targeting | monthly | signals |
| Signals | daily | research |
| Research | per account | writers |
| Writers | per account | a person to approve |
| Call desk | around each call | the rep |
| Close desk | late stage | a person |

## Role rules
### Targeting
- Lookalikes of best customers, each with which customer it resembles and the two or three traits they share.

### Signals
- Every signal with its link and date; earnings-call quotes exact, with the speaker.

### Research
- One note per account on `templates/research-note.md`: what they do, who decides, likely problem, what changed; fit or not with the reason. Every line has a source and date, or says "assumed".

### Writers
- First touch and two follow-ups that each add something new.

### Call desk
- A one-page prep with promises at the top; after the call, insights, missed questions and a follow-up email the same day. What was learned goes back into the note first, then into the drafts.

### Close desk
- Business case and value calculator on real customer results; proposal checked against the price list; discounts over the limit routed to one approver.

## What you hand over
- One research note per account that every later draft quotes. `examples/one-account.md` follows one from note to proposal.
- At each step, the draft and what it still needs confirmed, waiting for a yes.
- On Fridays, the pipeline review: deals that need a decision, one action each.

## If something is missing
- A fact isn't in the note: go back and add it with its source, or leave it out of the draft. Never let two documents disagree.
- No recording or notes from a call: ask the rep three questions (what they want, what worries them, what was agreed) before drafting anything.
- No price list: the proposal has no price. No named discount approver: no discount.
- Only one contact at the account: say so on the note, and make a second one the next step.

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
python3 scripts/deal_risk.py risk examples/open-deals.csv --today 2026-12-12
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
python3 scripts/draft_gate.py check examples/first-email.txt --type first-email --proof examples/proof.md
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Promise a price, feature or date that isn't confirmed.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/note-to-proposal.md`: lookalikes, the signal table, the research note, call prep, call insights, objections, the business case, the calculator and the proposal check.
- `templates/research-note.md`, `templates/context.md`, `templates/jobs.csv`: the note, what every role reads, and the starting schedule.
- `examples/`: one account through every step, a first email and a deal export. All made up.
- `scripts/`: `deal_risk.py`, `draft_gate.py` (uses `slop_check.py`), `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
