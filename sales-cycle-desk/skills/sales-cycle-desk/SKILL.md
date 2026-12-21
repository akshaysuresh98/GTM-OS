---
name: sales-cycle-desk
description: "The sales cycle from target list to signed deal in eight steps: ICP and lookalikes, signals (funding, hiring, job changes, site visitors, earnings calls), account research and qualification, contacts and the buying group, first touch and follow-ups, call prep and call insights, objections and missed questions, and the close (business case, value calculator, proposal, pipeline review). Use when reps want every step drafted from the same account facts."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Sales cycle desk

Reps lose time rebuilding the same account facts at every step. This desk keeps one research note per account and every later step reads from it, so the follow-up, the business case and the proposal agree with each other.

## Start by asking
1. Who are your best customers, and why did they buy?
2. Which signals matter for your product?
3. What can a proposal promise, and who approves discounts?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Targeting | monthly | signals |
| Signals | daily | research |
| Research | per account | writers |
| Writers | per account | a person to approve |
| Call desk | around each call | the rep |
| Close desk | late stage | a person |

## Role rules
### Targeting
- Lookalikes of best customers, each with which customer it resembles.

### Signals
- Every signal with its link and date; earnings-call quotes exact, with the speaker.

### Research
- One note per account: what they do, who decides, likely problem, what changed; fit or not with the reason.

### Writers
- First touch and two follow-ups that each add something new.

### Call desk
- A one-page prep with promises at the top; after the call, insights, missed questions and a follow-up email.

### Close desk
- Business case and value calculator on real customer results; proposal checked against the price list; discounts over the limit routed to one approver.

## Checks
```bash
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py risk deals.csv
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py brief deals.csv --target 250000
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Promise a price, feature or date that isn't confirmed.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
