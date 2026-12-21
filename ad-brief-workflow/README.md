# Ad brief workflow

Long-running, duplicated ads show what competitors pay to scale. This workflow turns them into briefs for your product, checked against what you already tested and scored before an editor spends time on them.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Puller | monthly | ranker |
| Ranker and breakdown | monthly | brief writer |
| Brief writer | per batch | scorer |
| Scorer | per draft | a person and the editor |

Each role's rules, what it never does and where a person decides are in [skills/ad-brief-workflow/SKILL.md](skills/ad-brief-workflow/SKILL.md).

## Try it

```bash
bash ad-brief-workflow/examples/run-example.sh
```

It checks the team's starting job list (`skills/ad-brief-workflow/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/ad-brief-workflow/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/ad_launch_check.py --plan launch.csv --campaign-budget 300
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
