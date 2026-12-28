---
name: abm-account-desk
description: "Use when a team runs account-based work step by step: tier rules from won deals, building and qualifying an account list, picking accounts with a live reason this week, an account brief, a one-page account site with a value calculator, the two touches, engagement alerts, or a business case and proposal after a call. For the shared memory behind it use abm-brain; for a sales cycle without account pages use sales-cycle-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# ABM account desk

Research and coordination used to limit account-based work to a few big accounts. Here agents do the research and drafting for each step, one person reviews the story, and the account list, pages and signals all live in one ABM brain.

**Use another skill when:** you want to set up the memory these steps read and write (abm-brain), you sell without account pages (sales-cycle-desk), or you only need one call prepped or one deal checked (deal-desk).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What do your won deals have in common, and what deal size and headcount set each tier?
2. Which data sources feed the account list?
3. Which page tool tracks views per account?
4. Who reviews pages and approves each touch?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| ICP and tiers | monthly | list builder |
| List builder and qualifier | monthly | signal watcher |
| Signal watcher | weekly | brief writer |
| Brief writer | per account | page writer |
| Page writer | per brief | a person, then the two touches |
| Engagement watcher | daily | account owner |
| After-call writer | after each call | a person |

## Role rules
### ICP and tiers
- Keeps only traits most won deals share, each with its count; tier rules are filters anyone can apply without asking.

### List builder and qualifier
- Merges sources on domain, removes duplicates, and labels each account fit, not a fit or unclear with the deciding line from its site.

### Signal watcher
- Funding, hiring for the problem, new leaders in the buying group, and engagement; each signal with its link and date.

### Brief writer
- One page: buying group, this year's goals in the company's words, earnings-call quotes for public companies with speaker and date, the closest won and lost deals, where the offer fits, and what nobody knows yet.

### Page writer
- One page per account with a calculator on real customer results, built as in `references/brief-page-and-close.md`; a heads-up message first, then the email with the page two days later.

### Engagement watcher
- Heat from opens, forwards, calculator use, pricing visits and replies; new visitors who weren't sent the page alert the owner.

### After-call writer
- Questions that were missed, a follow-up email, a business case and a proposal draft, each for review. Anything the call didn't settle appears as a question, never as a filled-in answer.

## What you hand over
- This week's accounts, each with its live reason, link and date, and why the others wait.
- Per account: a one-page brief, the page copy with a calculator whose every assumption is visible, and the two touches, waiting for a yes. `examples/account-brief.md` is a finished one.
- After a call: the follow-up, the business case and the proposal draft, each marked with what still needs confirming.

## If something is missing
- Fewer than ten won deals with a reason: write the tier rules as a guess, say so, and review them after the next five.
- No real customer result: leave the calculator off the page. A made-up number loses the account.
- A role in the buying group has no clear person: leave it blank and make it the first question on the call.
- The page tool can't show new visitors: skip the forward alert and ask the champion who else has seen it.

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
python3 scripts/account_engagement.py heat --events examples/abm-events.csv --today 2026-12-21       # exit 1: two accounts are warm, one went cold
python3 scripts/account_engagement.py forwards --sent examples/abm-sent.csv --visits examples/abm-visits.csv   # exit 1: a page was passed on
python3 scripts/account_engagement.py signals --acted examples/abm-acted.csv                       # exit 1: one signal never led to a meeting
python3 scripts/draft_gate.py check examples/touch-2-email.txt --type reply --proof examples/proof.md   # the second touch carries the page link, so it is checked as a reply
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Send a page or either touch before a person reviewed it.
- Alert the buyer about their own engagement; alerts go to the account owner only.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/brief-page-and-close.md`: tier rules, the qualifier's labels, the brief, the page and calculator, the two touches, alerts, and the after-call set.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: one account from reason to touches, plus engagement and deal exports. All made up.
- `scripts/`: `account_engagement.py`, `deal_risk.py`, `draft_gate.py` (uses `slop_check.py`), `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
