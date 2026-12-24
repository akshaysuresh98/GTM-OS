# Two-person GTM stack

Two roles, one loop: the GTM engineer finds and works accounts; the content engineer makes those accounts already know you; whoever engages twice comes back to outbound as a warm signal.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| GTM engineer | daily | content engineer and a person |
| Content engineer | weekly | GTM engineer and a person |

Each role's rules, what it never does and where a person decides are in [skills/two-person-gtm-stack/SKILL.md](skills/two-person-gtm-stack/SKILL.md).

## Try it

```bash
bash two-person-gtm-stack/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/two-person-gtm-stack/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/two-person-gtm-stack/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd two-person-gtm-stack/skills/two-person-gtm-stack`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/step1-email.txt --type first-email --proof examples/proof.md
python3 scripts/draft_gate.py check examples/step2-linkedin.txt --type linkedin --proof examples/proof.md
python3 scripts/own_history.py rate --history examples/friday-log.csv --current examples/this-week.csv         # exit 1: replies are fine, few are positive
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
