# Full funnel sales team

A dozen agents grouped in four stages: choose accounts, choose contacts, draft outreach, manage the pipeline. All of them draw on a single sales memory and hand work over in one team channel; a teammate approves anything before it leaves.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Step | Role | Hands to |
|---|---|---|
| Accounts | ICP agent | signal finder, lookalike finder |
| Accounts | Signal finder | buying-group mapper |
| Accounts | Lookalike finder | buying-group mapper |
| People | Buying-group mapper | contact finder |
| People | Contact finder | researcher |
| People | Researcher | email and LinkedIn writers, for leads scored 80 or more |
| Outreach | Email writer | you, then follow-ups |
| Outreach | LinkedIn writer | you, then reply handler |
| Outreach | Reply handler | you |
| Pipeline | Follow-ups | you, then reply handler on any reply |
| Pipeline | Meeting prep | the rep, 30 minutes before each call |
| Pipeline | CRM keeper | screens each list before drafting starts, records each contact made, gets a yes before combining records |

Each role's rules, what it never does and where a person decides are in [skills/full-funnel-sales-team/SKILL.md](skills/full-funnel-sales-team/SKILL.md).

## Try it

```bash
bash full-funnel-sales-team/examples/run-example.sh
```

It checks the team's starting job list (`skills/full-funnel-sales-team/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/full-funnel-sales-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-campaigns.csv --current this-week.csv
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
