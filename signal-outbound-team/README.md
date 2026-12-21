# Signal outbound team

Seven agents split the prospecting day between them, and they share one rule: without a buying signal, nobody writes. A job title is only your reason to reach out; a signal is their reason to respond. A person approves every message.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Signal finder | weekdays at 07:00 | qualifier (strong and medium signals) |
| Competitor watcher | weekdays, with the signal finder | qualifier |
| Qualifier | when leads arrive | researcher (80 and up) |
| Researcher | when the qualifier passes leads | first message |
| First message | per brief | you, then follow-up or reply handler |
| Follow-up | 24 hours after the first message, no reply only | you |
| Reply handler | on any reply | you |

Each role's rules, what it never does and where a person decides are in [skills/signal-outbound-team/SKILL.md](skills/signal-outbound-team/SKILL.md).

## Try it

```bash
bash signal-outbound-team/examples/run-example.sh
```

It checks the team's starting job list (`skills/signal-outbound-team/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/signal-outbound-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check dm.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-weeks.csv --current this-week.csv
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
