# ABM brain

Research used to make account-based work expensive, so it was kept for a handful of accounts. Agents now handle that research, provided they keep what the team has already found out. This brain is that memory, shared by people and agents, and it learns which signals are worth acting on.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Intent reader | Monday morning | brief writer: the accounts with a live reason |
| Brief writer | per account picked | page writer |
| Page writer | per brief | a person to review |
| Upkeep | Friday | a person: proposed brain changes |

Each role's rules, what it never does and where a person decides are in [skills/abm-brain/SKILL.md](skills/abm-brain/SKILL.md).

## Try it

```bash
bash abm-brain/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/abm-brain/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/abm-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd abm-brain/skills/abm-brain`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind abm --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/account_engagement.py heat --events examples/abm-events.csv --today 2026-12-21       # exit 1: two accounts are warm, one went cold
python3 scripts/account_engagement.py forwards --sent examples/abm-sent.csv --visits examples/abm-visits.csv   # exit 1: a page was passed on
python3 scripts/account_engagement.py signals --acted examples/signal-yield.csv                    # exit 1: one signal never led to a meeting
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
