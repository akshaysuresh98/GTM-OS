# Video for AI search

AI assistants read video transcripts, so a video built around one question, answered early and captioned correctly, can be cited. A weekly check of the same questions shows whether it works.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Question finder | monthly | video planner |
| Video planner | per question | a person to approve |
| Caption and chapter desk | per video | a person to approve |
| Citation checker | weekly | the team |

Each role's rules, what it never does and where a person decides are in [skills/video-ai-search/SKILL.md](skills/video-ai-search/SKILL.md).

## Try it

```bash
bash video-ai-search/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/video-ai-search/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/video-ai-search/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd video-ai-search/skills/video-ai-search`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/answer_share.py template examples/buyer-questions.txt --runs 3 --engines chatgpt,perplexity --out /dev/null   # makes the blank run sheet; give --out a real file
python3 scripts/answer_share.py report examples/answer-runs.csv --us Tallowmere --competitors "Kestrel Spend,Arbolt" --previous examples/answer-runs-last-week.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
