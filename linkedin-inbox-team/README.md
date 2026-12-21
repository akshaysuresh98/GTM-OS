# LinkedIn inbox team

Seven agents make sure every reply gets an answer, and that only people who fit get the calendar. They draft; a person approves every message before it goes.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Reply watcher | every 15 minutes in working hours | sorter |
| Sorter | per reply | researcher |
| Researcher | per reply | objection handler or qualifier |
| Objection handler | objections and questions | you |
| Qualifier | interested replies | booker |
| Booker | interested and fitting | you, then the CRM |
| Quiet-thread follow-ups | each morning | you |

Each role's rules, what it never does and where a person decides are in [skills/linkedin-inbox-team/SKILL.md](skills/linkedin-inbox-team/SKILL.md).

## Try it

```bash
bash linkedin-inbox-team/examples/run-example.sh
```

It checks the team's starting job list (`skills/linkedin-inbox-team/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/linkedin-inbox-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 signal-engine/skills/signal-engine/scripts/slop_check.py replies/*.md
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check reply.txt --type reply --proof proof.md
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-weeks.csv --current this-week.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
