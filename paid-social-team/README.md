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

It checks the team's starting job list (`skills/paid-social-team/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/paid-social-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/ad_launch_check.py --plan launch.csv --campaign-budget 300 --naming 'Q1_[A-Za-z0-9_]+'
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py funnel --ads funnel.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py stages --ads ads.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py fading --weekly weekly.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py memo --results results.csv --target-cpa 40 --spend-gate 80 --plan 9000 --spend-to-date 9800
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py angles --quotes quotes.csv     # themes with two or more independent sources
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
