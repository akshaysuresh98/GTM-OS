# LinkedIn post team

Seven agents pass a post from research to the analyst, and the author checks and approves each step. Posts are judged by the calls they book, then leads, then comments.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Step | Role | Hands to |
|---|---|---|
| 1 | Researcher | breakdown agent |
| 2 | Breakdown agent | opening writer, ghostwriter |
| 3 | Opening writer | you pick, then the ghostwriter |
| 4 | Ghostwriter | editor |
| 5 | Editor | you, then the designer |
| 6 | Designer | you |
| 7 | Analyst | researcher and opening writer, weekly |

Each role's rules, what it never does and where a person decides are in [skills/linkedin-post-team/SKILL.md](skills/linkedin-post-team/SKILL.md).

## Try it

```bash
bash linkedin-post-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/linkedin-post-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/linkedin-post-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd linkedin-post-team/skills/linkedin-post-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 14 --min-accounts 1 --today 2026-12-21
python3 scripts/slop_check.py examples/draft.md
python3 scripts/content_numbers.py calls --items examples/post-tracker.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
