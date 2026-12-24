# Creator program method

Brands that scale with creators run it like a sales floor: many small creators, fast outreach, a fair price set from paid reach, and freedom in how the video is made. This module sets out the method and the numbers behind it.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Scout | weekly | outreach |
| Outreach | daily | a person to approve |
| Brief writer | per creator | the creator, after approval |
| Program reader | monthly | the team |

Each role's rules, what it never does and where a person decides are in [skills/creator-program-method/SKILL.md](skills/creator-program-method/SKILL.md).

## Try it

```bash
bash creator-program-method/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/creator-program-method/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/creator-program-method/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd creator-program-method/skills/creator-program-method`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/creator_price.py --paid-cpm 12 --creators examples/creators.csv                    # exit 1: one asked price is five times fair
python3 scripts/ecom_numbers.py affiliates --creators examples/ecom-affiliates.csv                 # exit 1: two shop creators don't clear the bar for a sample
python3 scripts/content_numbers.py outliers --items examples/video-items.csv --today 2026-12-21    # formats that work from small accounts
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
