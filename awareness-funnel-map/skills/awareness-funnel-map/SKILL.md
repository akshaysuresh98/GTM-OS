---
name: awareness-funnel-map
description: "Use when an ad account seems to talk only to people who already know the product, or someone asks to tag ads by buyer awareness (unaware, problem, solution, product, most aware), find empty or thin funnel stages, compare an account with a reference brand's ads, or match landing pages to stages. It maps and briefs the gap; to write the briefs use ad-brief-workflow."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Awareness funnel map

Most accounts crowd the bottom of the funnel. Mapping each ad to the stage its opening speaks to shows where the gaps are, and which landing page each stage should get.

**Use another skill when:** you need the briefs themselves (ad-brief-workflow), daily verdicts on live ads (paid-social-team), or the reference is a large library of creators' ads (creator-ads-library-method).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which account or reference brand to map?
2. Which landing pages exist for colder traffic?
3. Who approves new briefs?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Mapper | monthly | gap reader |
| Gap reader | monthly | brief writer |

## Role rules
### Mapper
- Tags each ad by what its opening assumes the viewer knows: nothing, the problem, the kind of fix, the product, or the offer. Uses the first line or first three seconds only, notes the words that decided it, and follows the tie-breaks in `references/stages.md`.
- Tags twenty ads, has a person tag the same twenty blind, and settles the differences before doing the rest.

### Gap reader
- Lists stages with no or few ads and stages sharing one landing page; colder stages need longer pages that teach the problem.
- Puts your shares next to the reference brand's. A gap matters when they pay to be there and you don't, or when your warm ads are getting more expensive because nobody new is coming in.

## What you hand over
- The map: every live ad with its stage and the words that decided it, each stage's share of ads and spend, and the page it lands on.
- The gaps, first one to brief at the top, each with the page it needs. `examples/map.md` is a finished one.
- Ads two people tagged differently, listed for a decision rather than quietly picked.

## If something is missing
- An ad's first line or first three seconds can't be read: tag it "unread" and leave it out of the shares. Don't tag from the product shot.
- No spend for the reference brand (a public library doesn't show it): compare shares of ads only, and say so.
- Fewer than 15 live ads: list them, but call the shares a rough picture.
- No page for a colder stage: that is the finding. Brief the page before the ad.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_decision.py stages --ads examples/ads-stages.csv     # ads per stage, thin and empty stages, stages sharing a page
python3 scripts/ad_decision.py pages --pages examples/lp-pages.csv       # exit 1: the sample pages don't match their stage
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/stages.md`: the five stages, how to tag an ad, tie-breaks, and what each stage's page needs.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: tagged ads, pages and a finished map. All made up.
- `scripts/`: `ad_decision.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
