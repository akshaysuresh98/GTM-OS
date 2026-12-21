---
name: two-person-gtm-stack
description: "How a two-person outbound team does the work of ten: a GTM engineer who runs signals, enrichment, scoring and sequences, and a content engineer who runs the content calendar, with each feeding the other (content warms accounts; repeat engagers go back to outbound as warm signals). Six routines: daily signal checks, account enrichment (champion, budget owner, checked emails), fit-times-intent scoring, a five-step sequence logged every Friday, a monthly content calendar and the warm hand-off. Use when a very small team runs outbound and content together."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Two-person GTM stack

Two roles, one loop: the GTM engineer finds and works accounts; the content engineer makes those accounts already know you; whoever engages twice comes back to outbound as a warm signal.

## Start by asking
1. Who plays each role?
2. Which signals and enrichment sources?
3. Which topics does the content calendar own?
4. Who approves sends and posts?

## The team
| Role | Runs | Hands to |
|---|---|---|
| GTM engineer | daily | content engineer and a person |
| Content engineer | weekly | GTM engineer and a person |

## Role rules
### GTM engineer
- Signals daily with links and dates; enrichment with checked emails only; fit times intent decides order; the sequence's results logged every Friday.

### Content engineer
- A monthly calendar aimed at the accounts being worked; anyone who engages twice goes back to the GTM engineer as a warm signal.

## Checks
```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
