# Paid ads brain

Ask a model what to test next with no memory and it suggests angles that lost months ago. With every bet, verdict and lesson kept in one place, the next brief starts from what the account has already shown.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Media agent | weekday mornings | a person: proposed verdicts |
| Creative agent | on request and weekly | a person: next tests |
| Upkeep | Friday | a person: lessons to record |

Each role's rules, what it never does and where a person decides are in [skills/paid-ads-brain/SKILL.md](skills/paid-ads-brain/SKILL.md).

## Try it

```bash
bash paid-ads-brain/examples/run-example.sh
```

It checks the team's starting job list (`skills/paid-ads-brain/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/paid-ads-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind paid-ads --out ./paid-ads-brain
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py fading --weekly weekly.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
