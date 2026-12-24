---
name: creator-ads-library-method
description: "Use when a software or app team wants to study a competitor's large library of creator-led ads and copy its structure, not its words: counting ads by brand page and creators' pages, grouping by niche, finding the repeated video recipe, the comment-to-DM keywords, the awareness stages and the angles that repeat. For running a paid creator programme use creator-program-method; for organic short video use ugc-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Creator ads library method

A big creator ad library shows what a competitor pays to keep running. Read it by structure (where ads run, the niches, the recipe, the trigger words, the awareness stage) and build your own version in six steps.

**Use another skill when:** you're ready to find, price and brief creators (creator-program-method), you want organic short videos tested on your own accounts (ugc-team), or the references are ordinary brand ads (ad-brief-workflow).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which competitors or reference brands to study?
2. Which ad library or export is available?
3. Who approves briefs and creator deals?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Library reader | monthly | pattern finder |
| Pattern finder | monthly | brief writer |
| Brief writer | per batch | a person to approve |

## Role rules
### Library reader
- Works through steps 1 to 3 of `references/six-steps.md`: counts live ads by source page, niche and awareness stage, one row per ad in the sheet. Long-running and duplicated ads mark what is being scaled, not proof of profit.

### Pattern finder
- Works through steps 4 and 5: the recipe that repeats (opening, demo, proof, call to comment) with timings from at least five ads, the keywords people comment, and the angles used most.

### Brief writer
- Step 6: turns each pattern into a brief for your product in your buyers' words, checked against your own test log. The brief says which part is structure (borrowed) and which part is yours.

## What you hand over
- The read-out: how many ads, from whose pages, in which niches, the recipe beat by beat, the trigger words, the stage split and the angles that repeat, each with ad links and the date read. `examples/read-out.md` is a finished one.
- One brief per pattern worth trying, in your buyers' words, waiting for a person's yes.
- What you could not see: spend, results, and ads that already ended.

## If something is missing
- The library caps or hides results: record how many you could load and call every share "of the ads we could see".
- You can't tell whether an ad ran from a creator's page: count it under "unclear", not under the brand.
- Only one competitor has the pattern: report it, but don't brief it until a second, unrelated brand or your own test log supports it.
- No product proof for an angle: leave it out of the briefs and say what proof is missing.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_decision.py stages --ads examples/ads-stages.csv              # the library by awareness stage
python3 scripts/content_numbers.py angles --quotes examples/angle-quotes.csv        # your buyers' words by theme, two unrelated sources or it waits
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Copy another brand's ad wording, names or footage.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/six-steps.md`: the six steps, the sheet to fill, how to read a recipe and what not to copy.
- `templates/library-sheet.csv`: one row per ad.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: a finished read-out, tagged ads and buyer quotes. All made up.
- `scripts/`: `ad_decision.py`, `content_numbers.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
