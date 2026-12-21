---
name: abm-brain
description: "A shared memory for account-based work across the whole target list: won and lost deals with reasons, each account's buying group and signals, every page sent and who viewed or passed it on, open questions from calls, positioning with sourced numbers, and a record of which signals led to meetings. Three agents read it to pick this week's accounts, write briefs and draft pages for a person to review. Use when a team wants account-based marketing beyond its top few accounts."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# ABM brain

Research used to make account-based work expensive, so it was kept for a handful of accounts. Agents now handle that research, provided they keep what the team has already found out. This brain is that memory, shared by people and agents, and it learns which signals are worth acting on.

## Start by asking
1. What deal size and headcount put an account in tier one, two or three?
2. Which CRM or sheet holds won and lost deals, and does each have a reason?
3. Which page tool tracks opens per account, and can it see new visitors at the same company?
4. Who reviews pages and approves the two touches?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Intent reader | Monday morning | brief writer: the accounts with a live reason |
| Brief writer | per account picked | page writer |
| Page writer | per brief | a person to review |
| Upkeep | Friday | a person: proposed brain changes |

## Role rules
### Intent reader
- Starts from the tier rules and the fit score, then keeps only accounts with a dated signal and its link.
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
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `abm`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind abm --out ./abm-brain     # lay out the files
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind abm --dir ./abm-brain     # what is still empty
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py heat --events events.csv          # which accounts are warming
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py forwards --sent sent.csv --visits visits.csv
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py signals --acted abm-brain/signals/signal-yield.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Put a calculator result on a page that isn't built from real customer results.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
