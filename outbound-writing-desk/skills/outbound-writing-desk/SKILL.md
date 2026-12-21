---
name: outbound-writing-desk
description: "The writing side of outbound in one desk: ICP, personas and offer definitions, trigger and pain finding, campaign angles, first messages and follow-ups, three-email sequences written for individual contributors, managers and heads of function, cold call scripts, the closing ask chosen by situation, reply handling, LinkedIn messages, a weekly outbound analysis and an idea stress test before anything is built. Use when a team wants every outbound message drafted the same disciplined way."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Outbound writing desk

Most outbound copy fails because it is written for nobody in particular. This desk writes to one seniority, one problem and one signal at a time, always with real proof or none, and keeps an analyst reading the results.

## Start by asking
1. Who do you sell to, at which seniority levels?
2. What real proof can be named (customers, results)?
3. Which channels (email, LinkedIn, phone), and who approves sends?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Definer | once, then quarterly | writers |
| Angle finder | per campaign | writers |
| Writers | per campaign | a person to approve |
| Caller prep | per call list | the caller |
| Reply handler | per reply | a person to approve |
| Analyst | weekly | the team |

## Role rules
### Definer
- ICP, personas and the offer in one line each, with the problem each persona feels.

### Angle finder
- Triggers and pains with sources; one angle per campaign.

### Writers
- Sequences per seniority as in `gtm-outbound/references/calls-seniority-ctas.md`; one problem per email; closing asks rotate by type; drafts pass the draft gate and the slop check.

### Caller prep
- A six-part call script with pauses marked and one short question per brush-off.

### Reply handler
- Answer first, one question at most, nothing unconfirmed.

### Analyst
- Rates the week against the team's own history and names the step where the funnel drops.

## Checks
```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py draft.txt
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history history.csv --current now.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Invent a metric, result or customer; with no proof, write without proof.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
