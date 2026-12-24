---
name: paid-ads-brain
description: "Use when a paid ads team keeps re-testing ideas that already lost, or asks what to test next: a shared memory of every ad with its tags, the bet written before it spent, the result, the verdict with its deciding number, the lesson, and buyers' words. Sets up the folder and a media and a creative agent that read it. For agents that also brief, launch and report use paid-social-team; for a single batch of briefs use ad-brief-workflow."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Paid ads brain

Ask a model what to test next with no memory and it suggests angles that lost months ago. With every bet, verdict and lesson kept in one place, the next brief starts from what the account has already shown.

**Use another skill when:** you want agents that launch, buy and report as well (paid-social-team), a one-off set of briefs (ad-brief-workflow), or a sale plan (sale-season-brain).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What is the target cost per result, and how much spend before an ad is judged?
2. Where do ad results come from, and is the result counted from the store or CRM?
3. Where are reviews, call notes and comments collected?
4. Who approves pauses, scales and budget changes?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Media agent | weekday mornings | a person: proposed verdicts |
| Creative agent | on request and weekly | a person: next tests |
| Upkeep | Friday | a person: lessons to record |

## Role rules
### Media agent
- Applies the written decision rules (`verdicts/decision-rules.md`) to full days only; an ad under its spend gate is not read; every verdict names its deciding number.

### Creative agent
- Checks the lessons file before proposing; an angle that lost returns only with a stated reason; proposals are written as bets.

### Upkeep
- Closes each stopped or scaled ad with a short lesson against its bet; adds new buyer quotes with source and date.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. The tags and decision rules come with starting values; change them once, then keep them fixed. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled brain: every live and past ad tagged, with its bet and its lesson.
- Each weekday: a proposed verdict per ad with the deciding number. Weekly: the next three tests, written as bets. `examples/verdicts-and-next-tests.md` is a finished one.
- Every Friday: a lesson for each ad that stopped or grew, waiting for a yes.

## If something is missing
- Old ads have no written bet: record the result, mark the bet "not written", and don't claim a lesson.
- Results come only from the ad platform: use them to compare ads, and say cost per result isn't confirmed by the store.
- Someone asks what to test and the lessons file is empty: propose from buyers' words and say there is no history yet.
- An ad is under its spend gate: "not read", whatever its click rate.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind paid-ads --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
python3 scripts/ad_decision.py fading --weekly examples/ads-weekly.csv     # exit 1: one angle is wearing out
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Launch an ad without a bet written in the hypotheses file.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind paid-ads --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a morning's verdicts, the next tests, and two ad exports. All made up.
- `scripts/`: `brain_scaffold.py`, `ad_decision.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
