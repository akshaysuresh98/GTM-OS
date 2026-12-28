# Search and AI search desk

Search work drowns in warnings. This desk ranks everything by clicks at stake, changes one thing at a time so the result can be read a month later, and treats AI answers as a second results page with its own weekly check.

> Please read the [Disclaimer](#disclaimer) before using this with real data or real people.

## The team

| Role | Runs | Hands to |
|---|---|---|
| Auditor | monthly | content desk |
| Keyword desk | monthly | content desk |
| Content desk | weekly | a person to approve |
| AI search desk | weekly | content desk |
| Link desk | quarterly | a person to approve |
| Reporter | monthly | the team |

Each role's rules, what it never does and where a person decides are in [skills/seo-ai-search-desk/SKILL.md](skills/seo-ai-search-desk/SKILL.md).

## Try it

```bash
bash seo-ai-search-desk/examples/run-example.sh
```

It runs every check in the skill on made-up sample files, starting with the job list: a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review. `skills/seo-ai-search-desk/examples/` shows what a finished result looks like.

## Use it

1. Fill `skills/seo-ai-search-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the skill's folder (`cd seo-ai-search-desk/skills/seo-ai-search-desk`). They work as written on the sample files; put your own export in their place:

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/seo_checks.py robots --robots examples/robots.txt        # exit 1: the sample blocks an answer crawler
python3 scripts/seo_checks.py decay --pages examples/seo-pages.csv        # exit 1: four pages are losing clicks
python3 scripts/seo_checks.py ctr --pages examples/seo-pages.csv          # exit 1: two titles underperform
python3 scripts/seo_checks.py cannibal --pairs examples/seo-pairs.csv     # exit 1: two pages compete for one query
python3 scripts/seo_checks.py clusters --serps examples/seo-serps.csv
python3 scripts/seo_checks.py titles --crawl examples/seo-crawl.csv       # exit 1: missing and duplicate titles
python3 scripts/seo_checks.py linkgap --links examples/seo-links.csv --us tallowmere.example --competitors kestrel.example,arbolt.example   # exit 1: two sites link to both rivals and not to you
python3 scripts/answer_share.py report examples/answer-runs.csv --us Tallowmere --competitors "Kestrel Spend,Arbolt" --previous examples/answer-runs-last-week.csv
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
