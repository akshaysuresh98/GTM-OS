---
name: ad-brief-workflow
description: "Paid social creative briefs in seven steps: pull the category's live ads launched in the last three months, keep the ones that run longest and are duplicated most, break each into opening, format, angle and offer, check each pattern against your own test log, write the brief (bet, audience, concept, openings in customers' words), break apart briefs where a single ad carries two promises, and score the draft before an editor sees it. Use when a creative team wants briefs grounded in what the category keeps paying for."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Ad brief workflow

Long-running, duplicated ads show what competitors pay to scale. This workflow turns them into briefs for your product, checked against what you already tested and scored before an editor spends time on them.

## Start by asking
1. Which competitors and reference brands?
2. Where is your test log?
3. Who scores and approves briefs?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Puller | monthly | ranker |
| Ranker and breakdown | monthly | brief writer |
| Brief writer | per batch | scorer |
| Scorer | per draft | a person and the editor |

## Role rules
### Puller
- Only live ads from the last three months in the category.

### Ranker and breakdown
- Days running and duplicates rank the ads; each broken down in one line per field.

### Brief writer
- Skips angles that already lost unless there's a stated reason; one promise per ad.

### Scorer
- Scores the opening, the fit with the audience and the visual idea; weak drafts go back before the editor sees them.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/ad_launch_check.py --plan launch.csv --campaign-budget 300
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Reuse a competitor's wording or footage.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
