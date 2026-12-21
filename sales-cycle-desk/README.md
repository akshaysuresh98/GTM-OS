# Sales cycle desk

Reps lose time rebuilding the same account facts at every step. This desk keeps one research note per account and every later step reads from it, so the follow-up, the business case and the proposal agree with each other.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Targeting | monthly | signals |
| Signals | daily | research |
| Research | per account | writers |
| Writers | per account | a person to approve |
| Call desk | around each call | the rep |
| Close desk | late stage | a person |

Each role's rules, what it never does and where a person decides are in [skills/sales-cycle-desk/SKILL.md](skills/sales-cycle-desk/SKILL.md).

## Try it

```bash
bash sales-cycle-desk/examples/run-example.sh
```

It checks the team's starting job list (`skills/sales-cycle-desk/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/sales-cycle-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py risk deals.csv
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py brief deals.csv --target 250000
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
