# Sale season brain

Big sales go wrong between teams: ads advertise an offer the website doesn't carry, the inbox and the ad account undercut each other on discounts, a winning ad is switched off by a stock-out. Every team reads the same file before acting.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Media buyer agent | daily during the season | a person: launches, steps, switch-offs |
| Offer agent | before each send and page change | a person: offer wording and email plan |

Each role's rules, what it never does and where a person decides are in [skills/sale-season-brain/SKILL.md](skills/sale-season-brain/SKILL.md).

## Try it

```bash
bash sale-season-brain/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/sale-season-brain/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/sale-season-brain/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd sale-season-brain/skills/sale-season-brain`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind sale-season --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
python3 scripts/ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 900 --stock-min 250
python3 scripts/ad_decision.py guard --mer 2.8 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 180 --stock-min 250   # exit 1: two guardrails fail, so the push waits
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
