---
name: signal-dm-system
description: "LinkedIn messages only to people who just gave a reason: signals (post commenters, people engaging with a competitor, job changers), an eight-question yes/no scorecard with points (a high score earns a DM), a first-message template per signal, follow-ups on day three, seven and fourteen, and replies for interested, not now and not a fit. Use when a team wants LinkedIn outreach that never touches a cold list."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Signal DM system

Never message a cold list. Score each person who just did something, write to the ones who clear the bar, and follow up three times with something new each time.

## Start by asking
1. Which signals matter (commenters, competitor engagers, job changers)?
2. What points does each scorecard question earn in your market?
3. Who approves every message?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Signal finder | daily | scorer |
| Scorer | per person | writer, at the bar or above |
| Writer | per person | a person to approve |
| Follow-ups and replies | daily | a person to approve |

## Role rules
### Signal finder
- Every person with the event, its link and its date.

### Scorer
- Eight yes/no questions with points; keep the points fixed for a month so weeks can be compared.

### Writer
- A first message shaped for the signal, with one question and no pitch.

### Follow-ups and replies
- Three follow-ups at most, each adding something; a reply stops them; interested, not now and not a fit each get their own short answer.

## Checks
```bash
python3 linkedin-outbound/skills/linkedin-outbound/scripts/lead_tracker.py check --tracker leads.csv --never never.csv
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check dm.txt --type linkedin --proof proof.md
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Message anyone below the scorecard bar or on the never-contact list.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
