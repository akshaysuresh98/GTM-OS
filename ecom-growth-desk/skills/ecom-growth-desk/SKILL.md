---
name: ecom-growth-desk
description: "Use when an online store wants its ads, landing pages, creators, email and numbers run as one weekly system, or asks to turn customer research into ad concepts, structure an ad account into campaigns, set test and scale rules, test the page after the click, plan email flows, find out why an ad or page doesn't sell, check ads against platform rules, audit ad account settings, or decide from margin after ads instead of the platform's return. For a sale period use sale-season-ad-team; for ads alone use paid-social-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# Ecom growth desk

Ecom teams usually lose money in the gaps: a winning angle never remade in other formats, a page that says something different from the ad, discounts that teach people to wait, and decisions made on the ad platform's own numbers. This desk runs the steps in order and lets margin decide.

**Use another skill when:** you're planning a sale period (sale-season-ad-team and sale-season-brain), you only run ads (paid-social-team), or you sell to businesses (marketing-lead-team).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Target margin after ads, return floor and spend tiers?
2. Where do reviews, comments, tickets and survey answers live?
3. Which store, email and ad tools, and who approves launches, budgets and sends?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Research | weekly | creative |
| Creative | per batch | ad account |
| Creators | weekly | ad account |
| Ad account | daily | a person: verdicts and moves |
| After the click | weekly | ad account |
| Email and retention | monthly | a person: flows to set live |
| Numbers | daily and weekly | everyone |

## Role rules
### Research
- One databank of customer words, verbatim with source and date; storylines and use moments drawn from it.

### Creative
- Core concept first (idea, situation, angle, stage, bucket, format, feeling), on the card in `references/playbook.md`; one promise per ad; a winning angle remade in every format before a new idea. Copy answers the buyer's six questions, and new angles start from a feeling no rival runs, both in `references/copy-check.md`.

### Creators
- Formats picked from posts far above their account's usual; creators priced against paid reach; shop affiliates clear a written bar before a sample.

### Ad account
- Tests, growth, re-engagement and customers in separate campaigns, with the rules in `references/playbook.md`; tests read after two or three full days and never under the spend gate; every move proposed with its number.
- Checks every batch against the platform's rules before launch, and the account's settings once a quarter, with `references/ad-rules-and-settings.md`.

### After the click
- The page matches the ad and answers all six questions in `references/copy-check.md`; one change per test, called on revenue per visitor.

### Email and retention
- Welcome, abandoned cart and next-order flows first, then win-back; retention ads with their own briefs; the steepest discounts stay on email. Sends only to people who agreed to get them.

### Numbers
- Margin after ads decides; tier moves only after seven days held; flag concentration before a winner dies.

## What you hand over
- The morning read: margin after ads, both return numbers, the verdict per ad and what waits for a yes.
- The weekly plan: up to three concepts, one page test, one email job, each with the number it should move. `examples/weekly-plan.md` is a finished one.
- Tier moves, launches and flows as proposals with the deciding number. Nothing goes live from here.

## If something is missing
- A cost is blank (product, shipping, fees, returns): ask for it. A blank is never a zero, and margin isn't reported without it.
- The store and the ad platform disagree: decide on the store's number and note the gap.
- Too few orders to read a page test: keep it running or test something bigger. Don't call it early.
- No customer words collected: the first week is research. No concepts yet.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--now` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ecom_numbers.py clean --gross 120000 --tax 18000 --discounts 9000 --returns 6000 --ad-spend 30000
python3 scripts/ecom_numbers.py margin --periods examples/ecom-periods.csv                         # exit 1: one month has a blank cost
python3 scripts/ecom_numbers.py tiers --days examples/ecom-days.csv --tiers examples/ecom-tiers.csv --current 2   # exit 1: a move up waits for a yes
python3 scripts/ecom_numbers.py concentration --launches examples/ecom-launches.csv                # exit 1: too much on one format and one product
python3 scripts/ecom_numbers.py rpv --test examples/ecom-test.csv                                  # exit 1: one arm is short of visitors
python3 scripts/ad_checks.py words examples/ad-copy.txt                            # exit 1: seven things to look at before launch
python3 scripts/ad_checks.py account --settings examples/account-settings.csv --platform-purchases 131 --store-orders 100   # exit 1: settings to fix, orders counted twice
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --now 2026-12-21T12:00:00+05:30
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Move a spend tier, launch, pause or set a flow live without a yes.
- Treat a missing cost as zero.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/playbook.md`: the databank, the concept card, the four campaigns, test and growth rules, page tests, email flows, and which number wins.
- `references/copy-check.md`: the six questions a buyer asks, and how to find a feeling no rival uses.
- `references/ad-rules-and-settings.md`, `templates/account-settings.csv`: what gets ads turned down, with sources, and the account settings to start from.
- `templates/customer-words.csv`, `templates/context.md`, `templates/jobs.csv`: the databank, what every role reads, and the starting schedule.
- `examples/`: store and ad exports and one weekly plan. All made up.
- `scripts/`: `ecom_numbers.py`, `ad_checks.py`, `ad_decision.py`, `ad_launch_check.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
