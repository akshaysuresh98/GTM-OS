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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/signal-outbound-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/signal-outbound-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd signal-outbound-team/skills/signal-outbound-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/first-message.txt --type linkedin --max-chars 600 --proof examples/proof.md   # up to about 75 words
python3 scripts/slop_check.py examples/first-message.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
