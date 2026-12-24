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

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/paid-ads-brain/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/paid-ads-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd paid-ads-brain/skills/paid-ads-brain`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind paid-ads --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
python3 scripts/ad_decision.py fading --weekly examples/ads-weekly.csv     # exit 1: one angle is wearing out
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
