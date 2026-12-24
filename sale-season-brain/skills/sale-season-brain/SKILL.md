---
name: sale-season-brain
description: "Use when a store plans its biggest sale (Black Friday, a launch week, a seasonal sale) and ads, email, site and support must agree: one playbook with starting rules for campaigns, day-one ads, winners, budget steps, email-only discounts, offer wording, guardrails and ending the sale. For agents that research and build the sale ads use sale-season-ad-team; outside a sale use ecom-growth-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Sale season brain

Big sales go wrong between teams: ads advertise an offer the website doesn't carry, the inbox and the ad account undercut each other on discounts, a winning ad is switched off by a stock-out. Every team reads the same file before acting.

**Use another skill when:** you need the ads researched and built (sale-season-ad-team), or it's an ordinary week (ecom-growth-desk, paid-ads-brain).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Sale dates, and how much spend stays on evergreen campaigns?
2. The return floor, acquisition-cost ceiling and stock minimum per product?
3. Which discount goes to email only?
4. Who approves launches, budget steps and switch-offs?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Media buyer agent | daily during the season | a person: launches, steps, switch-offs |
| Offer agent | before each send and page change | a person: offer wording and email plan |

## Role rules
### Media buyer agent
- Checks the guardrails before every push; a failed check holds the push.
- Moves a picking-up ad into its own ad set (moving and still ads apart) by the rule in `winners/winners.md`, only on a yes.

### Offer agent
- Keeps one wording for offer, guarantee and stock across ads, site, email and support; flags any product under its stock minimum before it is pushed.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Most files come with starting rules; change them to fit last season's numbers and write down why. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled playbook, agreed by whoever runs ads, email, site and support, before the first budget step.
- Each day of the season: the guard result, the proposed moves and one line per team. `examples/sale-day.md` is a finished one.
- The day after: what still names the sale, and three lessons for next season.

## If something is missing
- No numbers from last season: use this quarter's evergreen return as the floor, start smaller, and say the floor is a guess.
- Stock isn't updated daily: treat any product you can't confirm as under its minimum. It isn't pushed.
- Two teams show different offer wording: hold the push until one wording is on file and live everywhere.
- Nobody named to approve on a weekend: name them now. A sale without an approver runs at yesterday's budget.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind sale-season --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 900 --stock-min 250
python3 scripts/ad_decision.py guard --mer 2.8 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 180 --stock-min 250   # exit 1: two guardrails fail, so the push waits
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Push spend while any guardrail fails.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind sale-season --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/sale-day.md`: one day of the season, from the guard to each team's line. Made up.
- `scripts/`: `brain_scaffold.py`, `ad_decision.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists options.
