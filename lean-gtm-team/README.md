# Lean GTM team

A small B2B team rarely has people for every go-to-market job, so seven agents cover them and a coordinating agent keeps them on a timetable. Their output arrives as cards on a single board split into waiting and approved; nothing leaves the board or touches the CRM until it is approved.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands back | Waits for a yes on |
|---|---|---|---|
| Chief of staff | each morning and whenever work comes back | today's plan; a check on each card before review | any job off the timetable |
| Prospector | every morning | up to 25 accounts with a live signal, a first email for each | every email |
| Content marketer | three times a week | one LinkedIn post from a line a buyer said on a call | every post |
| Sales assistant | once a call ends | call notes for the CRM and a follow-up offering slots that are actually open | each note and follow-up |
| Proposal writer | the day of the call, when one is needed | the proposal | every proposal |
| Pipeline manager | when an open deal stalls or a lost one shows a change | a short nudge for stalled deals, a fresh note when a lost account changes | each message and each stage move |
| Competitor analyst | Monday | what changed per competitor, updated battlecards | nothing; read only |
| RevOps manager | every night, and Monday | the night's CRM fixes, the Monday pipeline and forecast report | every merge, edit or stage change |

Each role's rules, what it never does and where a person decides are in [skills/lean-gtm-team/SKILL.md](skills/lean-gtm-team/SKILL.md).

## Try it

```bash
bash lean-gtm-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/lean-gtm-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/lean-gtm-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd lean-gtm-team/skills/lean-gtm-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/deal_risk.py risk examples/open-deals.csv --today 2026-12-12                 # quiet and risky deals for the pipeline manager
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12   # the Monday report's starting point
python3 scripts/slop_check.py examples/follow-up-email.md                                    # every email and post before it becomes a card
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
