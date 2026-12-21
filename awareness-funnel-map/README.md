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

It checks the team's starting job list (`skills/awareness-funnel-map/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/awareness-funnel-map/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py stages --ads ads.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py pages --pages pages.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
