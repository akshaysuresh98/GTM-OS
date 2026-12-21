# ABM account desk

Research and coordination used to limit account-based work to a few big accounts. Here agents do the research and drafting for each step, one person reviews the story, and the account list, pages and signals all live in one ABM brain.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| ICP and tiers | monthly | list builder |
| List builder and qualifier | monthly | signal watcher |
| Signal watcher | weekly | brief writer |
| Brief writer | per account | page writer |
| Page writer | per brief | a person, then the two touches |
| Engagement watcher | daily | account owner |
| After-call writer | after each call | a person |

Each role's rules, what it never does and where a person decides are in [skills/abm-account-desk/SKILL.md](skills/abm-account-desk/SKILL.md).

## Try it

```bash
bash abm-account-desk/examples/run-example.sh
```

It checks the team's starting job list (`skills/abm-account-desk/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/abm-account-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py heat --events events.csv
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py forwards --sent sent.csv --visits visits.csv
python3 deal-desk/skills/deal-desk/scripts/account_engagement.py signals --acted acted.csv
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py brief deals.csv --target 250000
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
