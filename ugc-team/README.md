# UGC team

Seven agents, one job each, from formats that already work to next month's plan. They never invent a format: they find one that works, test it cleanly across creators, and let your own numbers decide. A person approves every brief, every creator contact and every final video.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Format finder | Monday | breakdown agent |
| Breakdown agent | per format | brief writer, hook miner |
| Hook miner | weekly | brief writer |
| Brief writer | per format | creator finder, launch planner |
| Creator finder | per brief | launch planner |
| Launch planner | weekly | numbers agent |
| Numbers agent | weekly | brief writer, launch planner |

Each role's rules, what it never does and where a person decides are in [skills/ugc-team/SKILL.md](skills/ugc-team/SKILL.md).

## Try it

```bash
bash ugc-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/ugc-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/ugc-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd ugc-team/skills/ugc-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/content_numbers.py outliers --items examples/video-items.csv --today 2026-12-21
python3 scripts/content_numbers.py angles --quotes examples/angle-quotes.csv
python3 scripts/content_numbers.py matrix --plan examples/ugc-plan.csv --accounts examples/ugc-accounts.csv        # exit 1: two hooks on one creator, and a post before warm-up ends
python3 scripts/content_numbers.py calls --items examples/video-calls.csv
python3 scripts/creator_price.py --paid-cpm 12 --creators examples/creators.csv                                  # exit 1: one asked price is five times fair
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
