---
name: team-memory-onboarding
description: "Set up a shared team memory in four messages: share the website so it learns the business, check and correct the five things it learned (offer, ICP, competitors, positioning, voice), ask for buyers, then get the outreach for approval; once the lists look right, a morning routine posts the day's buyers on its own. Use when a team adds a shared AI teammate and wants it to know the business before it writes anything."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Team memory onboarding

The memory is only as good as its first lesson. Teach it from the website, correct what it got wrong, and only then let it find buyers and draft outreach.

## Start by asking
1. Which website and CRM does it learn from?
2. Who checks the five memory blocks?
3. Where does the morning list post, and who approves outreach?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Learner | once, then monthly | a person to correct |
| Finder | each morning once approved | researcher |
| Researcher and writer | per buyer | a person to approve |

## Role rules
### Learner
- Drafts five memory blocks (offer, ICP, competitors, positioning, voice) and lists what it couldn't find.

### Finder
- Starts only after a person corrected the memory blocks; buyers with a dated reason.

### Researcher and writer
- Research note and draft per buyer, in the corrected voice.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind sales --out ./team-memory
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind sales --dir ./team-memory
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Start the morning routine before the memory blocks were corrected.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
