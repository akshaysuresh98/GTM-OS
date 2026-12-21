---
name: brand-brain
description: "The material a creative agent works from ahead of any brief: the product catalog, claims you may and may not make, palette and type, the current collection, a shot list and visual references, tone with lines you'd never write, and ads that already worked. A moodboard agent proposes directions and a visual agent produces assets in every channel size after a person picks one. Use when creative work keeps drifting off brand."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Brand brain

A chat model forgets the brand every time. This brain gives it the catalog, the rules and the winners, so a request turns into on-brand drafts that a person picks from.

## Start by asking
1. Which claims are allowed, and what proves each?
2. Which colours, fonts and shot rules are fixed?
3. Which ads worked best, and why?
4. Who approves directions and final assets?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Moodboard agent | per request | a person: pick a direction |
| Visual agent | after a direction is picked | a person: approve assets |

## Role rules
### Moodboard agent
- Builds two or three directions from the shot list, references and the collection brief; states which rule each follows.

### Visual agent
- Produces only the approved direction, sized per channel; every claim checked against the claims file; approved assets and new winners go back into the brain.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `brand`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind brand --out ./brand-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind brand --dir ./brand-brain
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Use a claim that isn't in the claims file, or a colour or font outside the brand kit.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
