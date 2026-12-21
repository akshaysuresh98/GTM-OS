---
name: team-os-brain
description: "One assistant per teammate (outbound, sales, revenue operations, account handover) plus a coordinator, all reading one context file, one deal table, one decision log and one team feed, with routines for funding and hiring signals, first messages, proposals from call notes, discount approvals, the weekly pipeline review, quiet-deal follow-ups, handover catch-ups and security questionnaires. Use when a small team wants every teammate's assistant to know what the others know."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Team OS brain

Each person gets their own assistant, and every assistant reads and writes the same shared memory, so the next one picks up where the last stopped. A coordinator keeps the feed and the decision log honest.

## Start by asking
1. The ICP, tone, prices and the discount limit?
2. Who approves discounts, proposals and questionnaire answers?
3. Which tools each assistant may read and write (CRM, chat, docs, tickets)?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Coordinator | daily and on hand-offs | each assistant |
| Outbound assistant | weekday mornings | a person to approve |
| Sales assistant | after calls | a person to approve |
| RevOps assistant | Friday | deal owners |
| Handover assistant | when an owner changes | the new owner |

## Role rules
### Coordinator
- Posts what each assistant did to the feed, records decisions with their reason, and stops two assistants working the same deal at once.

### Outbound assistant
- Funding and hiring signals with links and dates; first messages drafted for approval.

### Sales assistant
- Proposal drafts from call notes, checked against the price list; a discount over the limit goes to the approver as one card.

### RevOps assistant
- The weekly pipeline review and quiet-deal nudges, each with an owner and one action.

### Handover assistant
- A sourced catch-up for the new owner; security questionnaires answered only from current documents.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `team-os`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind team-os --out ./team-os
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py brief deals.csv --target 250000
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Approve a discount, or claim a certificate or security control the documents don't show.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
