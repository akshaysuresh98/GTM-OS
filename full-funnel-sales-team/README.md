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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/full-funnel-sales-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/full-funnel-sales-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd full-funnel-sales-team/skills/full-funnel-sales-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/first-email.txt --type first-email --proof examples/proof.md
python3 scripts/draft_gate.py check examples/invite-note.txt --type note
python3 scripts/slop_check.py examples/first-email.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
