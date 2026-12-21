---
name: creator-ads-library-method
description: "How to read a large library of live creator-led ads and run the same system for your own product: count the ads and where they run from (brand page or creators' own pages), group them by niche, find the recurring video recipe and the comment keywords that trigger a DM, sort every ad by the buyer's awareness stage, and list the few angles that repeat. Use when a software or app team wants to copy the structure of a proven creator ad machine, not its words."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Creator ads library method

A big creator ad library shows what a competitor pays to keep running. Read it by structure (where ads run, the niches, the recipe, the trigger words, the awareness stage) and build your own version in six steps.

## Start by asking
1. Which competitors or reference brands to study?
2. Which ad library or export is available?
3. Who approves briefs and creator deals?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Library reader | monthly | pattern finder |
| Pattern finder | monthly | brief writer |
| Brief writer | per batch | a person to approve |

## Role rules
### Library reader
- Counts live ads by source page, niche and awareness stage; long-running and duplicated ads mark what is being scaled, not proof of profit.

### Pattern finder
- The recipe that repeats (opening, demo, proof, call to comment), the keywords people comment, and the angles used most.

### Brief writer
- Turns each pattern into a brief for your product in your buyers' words, checked against your own test log.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py stages --ads ads.csv
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py angles --quotes quotes.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Copy another brand's ad wording, names or footage.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
