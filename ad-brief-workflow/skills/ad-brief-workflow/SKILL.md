---
name: ad-brief-workflow
description: "Use when a creative team needs paid social ad briefs built from what competitors keep running: pulling and ranking ads from a public ad library, breaking an ad into opening, format, angle and offer, checking an idea against a test log, writing or scoring a brief, or splitting an ad that makes two promises. To run the ads as well use paid-social-team; to map an account by awareness stage use awareness-funnel-map."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Ad brief workflow

Long-running, duplicated ads show what competitors pay to scale. This workflow turns them into briefs for your product, checked against what you already tested and scored before an editor spends time on them.

**Use another skill when:** you also want agents to launch and judge the ads (paid-social-team), the references are creators' ads for an app (creator-ads-library-method), or you want to see which awareness stages your ads miss (awareness-funnel-map).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which competitors and reference brands?
2. Where is your test log?
3. Who scores and approves briefs?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Puller | monthly | ranker |
| Ranker and breakdown | monthly | brief writer |
| Brief writer | per batch | scorer |
| Scorer | per draft | a person and the editor |

## Role rules
### Puller
- Live ads in the category that started in the last three months, one row per ad with its link and first-seen date. Public ad libraries only; links, never downloaded media.

### Ranker and breakdown
- Ranks by copies, then days running, at most three ads per brand, and keeps the top ten to fifteen. Breaks each into one line per field (`references/workflow.md`, step 3). A long run shows what they pay to scale, not that it makes money.

### Brief writer
- Checks the test log first: an angle that lost comes back only with a named change (new proof, new audience, a fixed page). Writes the bet, one promise per ad and three to five openings in customers' words.

### Scorer
- Scores each draft out of 100 on the card in `references/workflow.md`. 75 or more goes to a person and then the editor; 55 to 74 goes back with the two changes worth most points; under 55 is dropped.

## What you hand over
- One brief per ad in the shape of `templates/brief.md`: the bet, one promise, three to five openings from customers' words, and its score. `examples/scored-brief.md` is a finished one.
- The ranked pull with a link on every ad, and one line on each pattern you skipped and why.
- One new row per brief in the test log, so next month starts from what this month learned.

## If something is missing
- No test log: start one from `templates/test-log.csv` and mark every brief "no history checked".
- No customer words (reviews, comments, calls, tickets): write the angle but leave the openings as `[needs a real quote]`. Don't invent what customers say.
- The library shows no run length or copy count for a brand: keep the ad as inspiration, unranked.
- The product can't back the promise: no brief. Say which proof would unlock it.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--now` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30   # the approved briefs as a launch plan
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80   # what the last batch showed, before the next one is briefed
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Reuse a competitor's wording or footage.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/workflow.md`: the seven steps, the breakdown fields, the one-promise test and the 100-point scorecard.
- `templates/brief.md`, `templates/test-log.csv`: the brief and the log.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: a scored brief, a launch plan and results. All made up.
- `scripts/`: `ad_launch_check.py`, `ad_decision.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
