---
name: sales-brain
description: "A shared memory for finding and winning buyers: who you sell to and turn down, the people in a deal, accounts and their stage, call notes in buyers' words, objections with what answers them, the open pipeline, your writing voice and competitors from real deals. A finder agent and a research agent read it and draft outreach for a person to approve. Use when a sales team wants agents that already know the business before they write."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Sales brain

A model in an empty chat knows nothing about your business, so every draft starts generic. This brain gives the finder and the researcher the same memory the team has: who buys, what they said, what they push back on and how you write.

## Start by asking
1. Who do you sell to, and who do you turn away?
2. Where are call notes and won/lost reasons kept today?
3. Which signals mean a buyer may be ready this week?
4. Who approves outreach, and where?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Finder | weekday mornings | researcher: people with a dated signal |
| Researcher | per person found | a person: research note and draft |
| Upkeep | Friday | a person: proposed brain changes |

## Role rules
### Finder
- Keeps only people at companies that match the ICP, with a signal that has a link and a date; skips customers, open deals and the never-contact list.

### Researcher
- Reads past calls, objections and the voice file before drafting; every fact linked; drafts follow `voice/voice.md` and pass the draft gate before review.

### Upkeep
- Adds new calls and objections in buyers' words, moves deals in the pipeline file, and flags facts older than 90 days.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `sales`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind sales --out ./sales-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind sales --dir ./sales-brain
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py risk deals.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
