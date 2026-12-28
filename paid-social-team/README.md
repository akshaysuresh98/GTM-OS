# Paid social team

Eight agents, one job each, from what competitors pay to scale to scaling your own winners. They decide on the cost of the business result, not on cheap metrics, and every launch, pause and budget change waits for a person.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to | Waits for a yes on |
|---|---|---|---|
| Ad researcher | Monday | angle finder, brief writer | nothing; read only |
| Angle finder | weekly | brief writer | nothing; read only |
| Brief writer | when an angle is picked | creative maker | every brief |
| Creative maker | per brief | launcher | copy first, then paid generation |
| Launcher | per approved batch | media buyer | the recap and start time |
| Media buyer | weekday mornings | learnings keeper | every pause, scale or budget change |
| Reporter | weekday mornings, Monday | the team | nothing; read only |
| Learnings keeper | on every pause and scale, Friday digest | brief writer | each logged learning |

Each role's rules, what it never does and where a person decides are in [skills/paid-social-team/SKILL.md](skills/paid-social-team/SKILL.md).

## Try it

```bash
bash paid-social-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/paid-social-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/paid-social-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd paid-social-team/skills/paid-social-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30
python3 scripts/ad_checks.py words examples/ad-copy.txt                            # exit 1: seven things to look at before launch
python3 scripts/ad_checks.py account --settings examples/account-settings.csv --platform-purchases 131 --store-orders 100   # exit 1: settings to fix, orders counted twice
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv
python3 scripts/ad_decision.py stages --ads examples/ads-stages.csv
python3 scripts/ad_decision.py fading --weekly examples/ads-weekly.csv     # exit 1: one angle is wearing out
python3 scripts/ad_decision.py memo --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --plan 600 --spend-to-date 730
python3 scripts/content_numbers.py angles --quotes examples/angle-quotes.csv     # themes with two or more independent sources
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
