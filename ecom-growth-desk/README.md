# Ecom growth desk

Ecom teams usually lose money in the gaps: a winning angle never remade in other formats, a page that says something different from the ad, discounts that teach people to wait, and decisions made on the ad platform's own numbers. This desk runs the steps in order and lets margin decide.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Research | weekly | creative |
| Creative | per batch | ad account |
| Creators | weekly | ad account |
| Ad account | daily | a person: verdicts and moves |
| After the click | weekly | ad account |
| Email and retention | monthly | a person: flows to set live |
| Numbers | daily and weekly | everyone |

Each role's rules, what it never does and where a person decides are in [skills/ecom-growth-desk/SKILL.md](skills/ecom-growth-desk/SKILL.md).

## Try it

```bash
bash ecom-growth-desk/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/ecom-growth-desk/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/ecom-growth-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd ecom-growth-desk/skills/ecom-growth-desk`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ecom_numbers.py clean --gross 120000 --tax 18000 --discounts 9000 --returns 6000 --ad-spend 30000
python3 scripts/ecom_numbers.py margin --periods examples/ecom-periods.csv                         # exit 1: one month has a blank cost
python3 scripts/ecom_numbers.py tiers --days examples/ecom-days.csv --tiers examples/ecom-tiers.csv --current 2   # exit 1: a move up waits for a yes
python3 scripts/ecom_numbers.py concentration --launches examples/ecom-launches.csv                # exit 1: too much on one format and one product
python3 scripts/ecom_numbers.py rpv --test examples/ecom-test.csv                                  # exit 1: one arm is short of visitors
python3 scripts/ad_checks.py words examples/ad-copy.txt                            # exit 1: seven things to look at before launch
python3 scripts/ad_checks.py account --settings examples/account-settings.csv --platform-purchases 131 --store-orders 100   # exit 1: settings to fix, orders counted twice
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --now 2026-12-21T12:00:00+05:30
```

## Credits

Two ideas in `references/copy-check.md`, checking copy against what a buyer has to believe and looking for the emotion no rival runs, come from Vince Nijhof's method "How we scale on Meta". The questions, examples and checks here are our own wording. No affiliation or endorsement.

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
