# Awareness funnel map

Most accounts crowd the bottom of the funnel. Mapping each ad to the stage its opening speaks to shows where the gaps are, and which landing page each stage should get.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Mapper | monthly | gap reader |
| Gap reader | monthly | brief writer |

Each role's rules, what it never does and where a person decides are in [skills/awareness-funnel-map/SKILL.md](skills/awareness-funnel-map/SKILL.md).

## Try it

```bash
bash awareness-funnel-map/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/awareness-funnel-map/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/awareness-funnel-map/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd awareness-funnel-map/skills/awareness-funnel-map`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_decision.py stages --ads examples/ads-stages.csv     # ads per stage, thin and empty stages, stages sharing a page
python3 scripts/ad_decision.py pages --pages examples/lp-pages.csv       # exit 1: the sample pages don't match their stage
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
