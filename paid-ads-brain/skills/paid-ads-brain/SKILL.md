---
name: paid-ads-brain
description: "A memory of every ad the team has tested: tags (angle, format, audience, awareness stage), the bet behind each ad written before it spends, results and verdicts with the deciding number, lessons per batch, and buyers' words from reviews, calls, ad comments and forums. A media agent proposes verdicts each morning and a creative agent answers what to test next. Use when a paid team keeps re-testing ideas that already lost."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Paid ads brain

Ask a model what to test next with no memory and it suggests angles that lost months ago. With every bet, verdict and lesson kept in one place, the next brief starts from what the account has already shown.

## Start by asking
1. What is the target cost per result, and how much spend before an ad is judged?
2. Where do ad results come from, and is the result counted from the store or CRM?
3. Where are reviews, call notes and comments collected?
4. Who approves pauses, scales and budget changes?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Media agent | weekday mornings | a person: proposed verdicts |
| Creative agent | on request and weekly | a person: next tests |
| Upkeep | Friday | a person: lessons to record |

## Role rules
### Media agent
- Applies the written decision rules to full days only; an ad under its spend gate is not read; every verdict names its deciding number.

### Creative agent
- Checks the lessons file before proposing; an angle that lost returns only with a stated reason; proposals are written as bets.

### Upkeep
- Closes each stopped or scaled ad with a short lesson against its bet; adds new buyer quotes with source and date.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `paid-ads`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind paid-ads --out ./paid-ads-brain
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py fading --weekly weekly.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Launch an ad without a bet written in the hypotheses file.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
