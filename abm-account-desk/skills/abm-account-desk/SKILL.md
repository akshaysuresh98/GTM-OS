---
name: abm-account-desk
description: "Account-based work in seven steps run by agents and one person: find the ICP from won deals and write tier rules, build and qualify one merged account list, pick the accounts with a live reason this week, write the account brief (buying group, earnings calls, leaders' posts), send one reviewed page with a value calculator in two touches, watch opens and forwards and score account heat, and turn each call into a follow-up, a business case and a proposal. Use when a team wants ABM on hundreds of accounts, not only the top few."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# ABM account desk

Research and coordination used to limit account-based work to a few big accounts. Here agents do the research and drafting for each step, one person reviews the story, and the account list, pages and signals all live in one ABM brain.

## Start by asking
1. What do your won deals have in common, and what deal size and headcount set each tier?
2. Which data sources feed the account list?
3. Which page tool tracks views per account?
4. Who reviews pages and approves each touch?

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
- Buying group, this year's goals in the company's words, earnings-call quotes for public companies, and where the offer fits.

### Page writer
- One page per account with a calculator on real customer results; a heads-up message first, then the email with the page.

### Engagement watcher
- Heat from opens, forwards, calculator use, pricing visits and replies; new visitors who weren't sent the page alert the owner.

### After-call writer
- Questions that were missed, a follow-up email, a business case and a proposal draft, each for review.

## Checks
```bash
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py heat --events events.csv
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py forwards --sent sent.csv --visits visits.csv
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py signals --acted acted.csv
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py brief deals.csv --target 250000
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Send a page or either touch before a person reviewed it.
- Alert the buyer about their own engagement; alerts go to the account owner only.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
