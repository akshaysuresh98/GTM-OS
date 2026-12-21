---
name: awareness-funnel-map
description: "Map every live ad in an account (yours or a reference brand's) to the buyer's awareness stage, from unaware to most aware, with each stage's share of ads, the job its opening does, and the page it lands on; then compare your own account against it to find empty or thin stages. Use when an ad account talks only to people who already know the product."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Awareness funnel map

Most accounts crowd the bottom of the funnel. Mapping each ad to the stage its opening speaks to shows where the gaps are, and which landing page each stage should get.

## Start by asking
1. Which account or reference brand to map?
2. Which landing pages exist for colder traffic?
3. Who approves new briefs?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Mapper | monthly | gap reader |
| Gap reader | monthly | brief writer |

## Role rules
### Mapper
- Tags each ad by what its opening assumes the viewer knows: nothing, the problem, the kind of fix, the product, or the offer.

### Gap reader
- Lists stages with no or few ads and stages sharing one landing page; colder stages need longer pages that teach the problem.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py stages --ads ads.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py pages --pages pages.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
