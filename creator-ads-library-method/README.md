# Creator ads library method

A big creator ad library shows what a competitor pays to keep running. Read it by structure (where ads run, the niches, the recipe, the trigger words, the awareness stage) and build your own version in six steps.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Library reader | monthly | pattern finder |
| Pattern finder | monthly | brief writer |
| Brief writer | per batch | a person to approve |

Each role's rules, what it never does and where a person decides are in [skills/creator-ads-library-method/SKILL.md](skills/creator-ads-library-method/SKILL.md).

## Try it

```bash
bash creator-ads-library-method/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/creator-ads-library-method/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/creator-ads-library-method/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd creator-ads-library-method/skills/creator-ads-library-method`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_decision.py stages --ads examples/ads-stages.csv              # the library by awareness stage
python3 scripts/content_numbers.py angles --quotes examples/angle-quotes.csv        # your buyers' words by theme, two unrelated sources or it waits
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
