---
name: sale-season-brain
description: "One playbook for a big sale season that ads, email, site, offer and support all work from: the sale kept in its own campaign while evergreen ads keep their share, day-one ads, a rule for giving winners their own ad sets, budget pacing, the deepest discounts kept for email, the same offer and stock wording everywhere, how prospecting ads switch after the sale, and guardrails checked before each push. Use when a store prepares its biggest sale of the year."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Sale season brain

Big sales go wrong between teams: ads advertise an offer the website doesn't carry, the inbox and the ad account undercut each other on discounts, a winning ad is switched off by a stock-out. Every team reads the same file before acting.

## Start by asking
1. Sale dates, and how much spend stays on evergreen campaigns?
2. The return floor, acquisition-cost ceiling and stock minimum per product?
3. Which discount goes to email only?
4. Who approves launches, budget steps and switch-offs?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Media buyer agent | daily during the season | a person: launches, steps, switch-offs |
| Offer agent | before each send and page change | a person: offer wording and email plan |

## Role rules
### Media buyer agent
- Checks the guardrails before every push; a failed check holds the push.
- Moves a picking-up ad into its own ad set (moving and still ads apart) only on a yes.

### Offer agent
- Keeps one wording for offer, guarantee and stock across ads, site, email and support; flags any product under its stock minimum before it is pushed.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `sale-season`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind sale-season --out ./sale-brain
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 900 --stock-min 250
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Push spend while any guardrail fails.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
