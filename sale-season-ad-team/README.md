# Sale season ad team

Six agents with one shared rule: copy only what someone already paid to keep running, then rebuild it as your own. They look up which ads in your space stayed live longest last season, study the page each one sent people to, take the underlying angle (not the ad), remake it around your products and offer, put it live and read how it does. A person approves the briefs, the copy, the launch and every budget change.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Step | Role | Hands to | Waits for a yes on |
|---|---|---|---|
| 1 | Researcher | page reader | nothing; read only |
| 2 | Page reader | angle writer | nothing; read only |
| 3 | Angle writer | you, then the creative maker | every brief |
| 4 | Creative maker | you, then the launcher | copy, and any paid generation |
| 5 | Launcher | you, then the media buyer | the launch and its start time |
| 6 | Media buyer | you | every pause and scale |

Each role's rules, what it never does and where a person decides are in [skills/sale-season-ad-team/SKILL.md](skills/sale-season-ad-team/SKILL.md).

## Try it

```bash
bash sale-season-ad-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/sale-season-ad-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/sale-season-ad-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd sale-season-ad-team/skills/sale-season-ad-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30
python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --stable-days 3
python3 scripts/ad_decision.py guard --mer 2.9 --mer-floor 3.0 --cac 31 --cac-target 30 --stock 120 --stock-min 200   # exit 1: all three fail, so the push waits
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
