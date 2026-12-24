# LinkedIn sales team

Most LinkedIn outreach fails before anyone reads it: it goes to people with no reason to talk this week, it opens with the product, nobody writes a second time, and replies sit for days. Five agents each take one of those failures. They share a single lead table, where each lead carries one status and only the agent that owns that status may touch it. Every message is a draft until a person approves it.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Owns the status | Hands to |
|---|---|---|---|
| Prospector | weekday mornings | (adds rows as found) | researcher |
| Researcher | when a new lead arrives | found | opener, if the score is 70 or more |
| Opener | when a research note arrives | researched | a person to approve |
| Follow-ups | weekday mornings, after the prospector | sent | a person to approve; the replier once someone answers |
| Replier | whenever a reply comes in | replied | a person to approve, then the calendar |

A person owns "waiting for approval" and "booked". Nobody owns "parked" (it waits for a new signal) or "do not contact" (it never changes).

Each role's rules, what it never does and where a person decides are in [skills/linkedin-sales-team/SKILL.md](skills/linkedin-sales-team/SKILL.md).

## Try it

```bash
bash linkedin-sales-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/linkedin-sales-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/linkedin-sales-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd linkedin-sales-team/skills/linkedin-sales-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/lead_tracker.py check --tracker examples/lead-tracker.csv --never examples/never-contact.csv --today 2026-12-21   # exit 1: the sample table has six problems to find
python3 scripts/draft_gate.py check examples/opener.txt --type linkedin --proof examples/proof.md           # every opener, follow-up and reply before review
python3 scripts/slop_check.py examples/opener.txt                                                    # stock phrases and machine-writing tells
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
