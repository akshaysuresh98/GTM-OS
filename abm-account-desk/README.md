# ABM account desk

Research and coordination used to limit account-based work to a few big accounts. Here agents do the research and drafting for each step, one person reviews the story, and the account list, pages and signals all live in one ABM brain.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| ICP and tiers | monthly | list builder |
| List builder and qualifier | monthly | signal watcher |
| Signal watcher | weekly | brief writer |
| Brief writer | per account | page writer |
| Page writer | per brief | a person, then the two touches |
| Engagement watcher | daily | account owner |
| After-call writer | after each call | a person |

Each role's rules, what it never does and where a person decides are in [skills/abm-account-desk/SKILL.md](skills/abm-account-desk/SKILL.md).

## Try it

```bash
bash abm-account-desk/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/abm-account-desk/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/abm-account-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd abm-account-desk/skills/abm-account-desk`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/account_engagement.py heat --events examples/abm-events.csv --today 2026-12-21       # exit 1: two accounts are warm, one went cold
python3 scripts/account_engagement.py forwards --sent examples/abm-sent.csv --visits examples/abm-visits.csv   # exit 1: a page was passed on
python3 scripts/account_engagement.py signals --acted examples/abm-acted.csv                       # exit 1: one signal never led to a meeting
python3 scripts/draft_gate.py check examples/touch-2-email.txt --type reply --proof examples/proof.md   # the second touch carries the page link, so it is checked as a reply
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
