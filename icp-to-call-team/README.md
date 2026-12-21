# ICP to call team

A lead agent and nine agents take one ICP all the way to booked calls. They all read one shared brain, each owns one step, and the lead checks every hand-off. Every message waits for a person's yes.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Step | Role | Hands to |
|---|---|---|
| 0 | GTM lead | assigns each step, checks hand-offs, posts the daily summary |
| 1 | ICP agent | signal finder |
| 2 | Signal finder | CRM checker |
| 3 | CRM checker | researcher |
| 4 | Researcher | buying-group mapper, for accounts scored 80 or more |
| 5 | Buying-group mapper | opening-message writer |
| 6 | Opening-message writer | a person to approve, then follow-ups |
| 7 | Follow-ups | reply handler, as soon as anyone answers |
| 8 | Reply handler | you |
| 9 | Analyst | GTM lead, every Friday |

Each role's rules, what it never does and where a person decides are in [skills/icp-to-call-team/SKILL.md](skills/icp-to-call-team/SKILL.md).

## Try it

```bash
bash icp-to-call-team/examples/run-example.sh
```

It checks the team's starting job list (`skills/icp-to-call-team/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/icp-to-call-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-campaigns.csv --current this-week.csv   # the analyst
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md              # blocks placeholders, unsourced figures, links
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
