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

It checks the team's starting job list (`skills/two-person-gtm-stack/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/two-person-gtm-stack/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
