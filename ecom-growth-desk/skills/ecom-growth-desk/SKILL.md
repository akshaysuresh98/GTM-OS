---
name: ecom-growth-desk
description: "An ecom growth desk in seven steps: customer research into storylines and use moments, creative from a written core concept, creators and short-video formats, a four-campaign ad account with test and growth rules, the page after the click with one-change tests on revenue per visitor, email flows and retention, and the numbers that overrule each other (margin after ads, blended return on clean revenue, new-customer return, spend tiers, concentration). Use when a store wants its ads, pages, email and numbers run as one system."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Ecom growth desk

Ecom teams usually lose money in the gaps: a winning angle never remade in other formats, a page that says something different from the ad, discounts that teach people to wait, and decisions made on the ad platform's own numbers. This desk runs the steps in order and lets margin decide.

## Start by asking
1. Target margin after ads, return floor and spend tiers?
2. Where do reviews, comments, tickets and survey answers live?
3. Which store, email and ad tools, and who approves launches, budgets and sends?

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
- Core concept first (idea, situation, angle, stage, bucket, format, feeling); one promise per ad; a winning angle remade in every format before a new idea.

### Creators
- Formats picked from posts far above their account's usual; creators priced against paid reach; shop affiliates clear a written bar before a sample.

### Ad account
- Tests, growth, re-engagement and customers in separate campaigns; tests read after two or three full days; every move proposed with its number.

### After the click
- The page matches the ad; one change per test, called on revenue per visitor.

### Email and retention
- Welcome, abandoned cart and next-order flows; retention ads with their own briefs; the steepest discounts stay on email.

### Numbers
- Margin after ads decides; tier moves only after seven days held; flag concentration before a winner dies.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/ecom_numbers.py clean --gross 120000 --tax 18000 --discounts 9000 --returns 6000 --ad-spend 30000
python3 growth-plays/skills/growth-plays/scripts/ecom_numbers.py margin --periods periods.csv
python3 growth-plays/skills/growth-plays/scripts/ecom_numbers.py tiers --days days.csv --tiers tiers.csv --current 2
python3 growth-plays/skills/growth-plays/scripts/ecom_numbers.py concentration --launches launches.csv
python3 growth-plays/skills/growth-plays/scripts/ecom_numbers.py rpv --test test.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
python3 growth-plays/skills/growth-plays/scripts/ad_launch_check.py --plan launch.csv --campaign-budget 300
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Move a spend tier, launch, pause or set a flow live without a yes.
- Treat a missing cost as zero.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
