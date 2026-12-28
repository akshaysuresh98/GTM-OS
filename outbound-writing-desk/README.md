# Outbound writing desk

Most outbound copy fails because it is written for nobody in particular. This desk writes to one seniority, one problem and one signal at a time, always with real proof or none, and keeps an analyst reading the results.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Definer | once, then quarterly | writers |
| Angle finder | per campaign | planner |
| Planner | per campaign | writers |
| Writers | per campaign | a person to approve |
| Caller prep | per call list | the caller |
| Reply handler | per reply | a person to approve |
| Analyst | weekly | the team |

Each role's rules, what it never does and where a person decides are in [skills/outbound-writing-desk/SKILL.md](skills/outbound-writing-desk/SKILL.md).

## Try it

```bash
bash outbound-writing-desk/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/outbound-writing-desk/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/outbound-writing-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd outbound-writing-desk/skills/outbound-writing-desk`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/campaign_shape.py check examples/campaign-plan.csv --people 140      # the plan: steps, waits, stops, list size
python3 scripts/draft_gate.py check examples/head-email-1.txt --type first-email --proof examples/proof.md
python3 scripts/draft_gate.py check examples/head-email-2.txt --type follow-up --proof examples/proof.md
python3 scripts/slop_check.py examples/head-email-1.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
