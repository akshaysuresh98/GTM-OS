# Team OS brain

Each person gets their own assistant, and every assistant reads and writes the same shared memory, so the next one picks up where the last stopped. A coordinator keeps the feed and the decision log honest.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Coordinator | daily and on hand-offs | each assistant |
| Outbound assistant | weekday mornings | a person to approve |
| Sales assistant | after calls | a person to approve |
| RevOps assistant | Friday | deal owners |
| Handover assistant | when an owner changes | the new owner |

Each role's rules, what it never does and where a person decides are in [skills/team-os-brain/SKILL.md](skills/team-os-brain/SKILL.md).

## Try it

```bash
bash team-os-brain/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/team-os-brain/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/team-os-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd team-os-brain/skills/team-os-brain`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind team-os --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
