---
name: creator-program-method
description: "How a consumer brand turns creators into its main growth channel, as a method rather than one brand's story: an in-house team that sources and manages creators, scouting outside your own feed, paying creators against half your paid reach cost, briefing the outcome instead of a script, judging the program on total growth rather than last-click credit, and running a shop affiliate program with a listing worth promoting and a bar creators clear before a sample. Use when a brand wants creators to carry more of its growth."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Creator program method

Brands that scale with creators run it like a sales floor: many small creators, fast outreach, a fair price set from paid reach, and freedom in how the video is made. This module sets out the method and the numbers behind it.

## Start by asking
1. What do you pay per thousand views on paid social for the same audience?
2. Which shop platform, if any, and what are its fees?
3. Who signs creator deals and approves samples?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Scout | weekly | outreach |
| Outreach | daily | a person to approve |
| Brief writer | per creator | the creator, after approval |
| Program reader | monthly | the team |

## Role rules
### Scout
- Looks outside the team's own feed and favourites; keeps creators whose existing videos already fit the format.

### Outreach
- Prices each deal against paid reach before the first message; drafts only.

### Brief writer
- States the result wanted and the product moments that must appear; leaves the delivery to the creator.

### Program reader
- Judges the program on total sales and new-customer growth alongside paid, not on last-click credit alone; shop affiliates must clear the written bar before a sample.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/creator_price.py --paid-cpm 12 --creators creators.csv
python3 growth-plays/skills/growth-plays/scripts/ecom_numbers.py affiliates --creators affiliates.csv
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py outliers --items items.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Agree a creator fee or send a sample without a yes.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
