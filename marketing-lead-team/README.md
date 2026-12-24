# Marketing lead team

A lead agent sets the plan and reads back the results; seven desks carry it out. The lead suggests and records, a person approves. Money, brand and anything sent out need that approval. All desks work from one shared context file, which keeps ads, posts, emails and pages consistent.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Does | Hands to | Waits for a yes on |
|---|---|---|---|---|
| Marketing lead | Monday review, Thursday budget check | reads every desk's output, writes the review and one brief per desk, keeps the decision log | each desk | every proposal |
| Paid ads desk | weekday mornings | a verdict per ad from the decision rules | lead, creative desk | every pause, scale or budget change |
| Creative desk | Monday, then during the week | what competitors keep paying for, briefs, then files | launcher (paid ads desk) | copy before any image is made, paid generation |
| Content desk | during the week | the giveaway post loop: post, keyword, DM, two follow-ups | lead | every post and DM |
| Email desk | before each send | sends planned around offers and stock | lead | every send |
| Landing pages desk | when a page or its traffic changes | matches each page to how aware its visitors are | lead | every page change |
| Positioning desk | Friday | keeps the shared context true from calls and won and lost deals | every desk | every change to the context file |
| Reporting desk | weekday mornings, Monday memo | spend, cost per result, blended return, pacing; the three numbers that cost the most | lead | nothing; it only reports |

Each role's rules, what it never does and where a person decides are in [skills/marketing-lead-team/SKILL.md](skills/marketing-lead-team/SKILL.md).

## Try it

```bash
bash marketing-lead-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/marketing-lead-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/marketing-lead-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd marketing-lead-team/skills/marketing-lead-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80      # paid ads desk
python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv                                         # where the funnel breaks
python3 scripts/ad_decision.py memo --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --plan 600 --spend-to-date 730
python3 scripts/ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55       # Thursday check, before any push
python3 scripts/ad_decision.py pages --pages examples/lp-pages.csv                           # exit 1: the sample pages don't match their stage
python3 scripts/ad_decision.py fading --weekly examples/ads-weekly.csv     # exit 1: one angle is wearing out
python3 scripts/slop_check.py examples/monday-review.md                                      # any copy before review
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
