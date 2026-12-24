# LinkedIn content team

Posting every week is many small jobs: the idea, the opening, the format, the resource, the visual and the replies. Six agents each take one, hand work to the next in one chat, and a person approves every step that goes public.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Step | Role | When | Hands to |
|---|---|---|---|
| 1 | Idea finder | Monday | you pick the week's ideas, then the opening writer |
| 2 | Opening writer | once an idea is picked | you pick one of three, then the post writer or giveaway builder |
| 3 | Post writer | posts without a resource | you, then the visual designer |
| 4 | Giveaway builder | posts that give something away | you, then the visual designer and inbox agent |
| 5 | Visual designer | after the text is signed off | a person to approve |
| 6 | Inbox agent | as soon as a post goes up | a person, then the idea finder with the questions readers raised |

Each role's rules, what it never does and where a person decides are in [skills/linkedin-content-team/SKILL.md](skills/linkedin-content-team/SKILL.md).

## Try it

```bash
bash linkedin-content-team/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/linkedin-content-team/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/linkedin-content-team/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd linkedin-content-team/skills/linkedin-content-team`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 30 --min-accounts 1 --today 2026-12-21
python3 scripts/content_numbers.py calls --items examples/my-posts.csv
python3 scripts/slop_check.py examples/draft.md
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
