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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/linkedin-inbox-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/linkedin-inbox-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd linkedin-inbox-team/skills/linkedin-inbox-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/reply-objection.txt --type reply --proof examples/proof.md
python3 scripts/slop_check.py examples/reply-objection.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
