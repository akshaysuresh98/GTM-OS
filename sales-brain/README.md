# Sales brain

A model in an empty chat knows nothing about your business, so every draft starts generic. This brain gives the finder and the researcher the same memory the team has: who buys, what they said, what they push back on and how you write.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Finder | weekday mornings | researcher: people with a dated signal |
| Researcher | per person found | a person: research note and draft |
| Upkeep | Friday | a person: proposed brain changes |

Each role's rules, what it never does and where a person decides are in [skills/sales-brain/SKILL.md](skills/sales-brain/SKILL.md).

## Try it

```bash
bash sales-brain/examples/run-example.sh
```

It checks the team's starting job list (`skills/sales-brain/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/sales-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind sales --out ./sales-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind sales --dir ./sales-brain
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py risk deals.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
