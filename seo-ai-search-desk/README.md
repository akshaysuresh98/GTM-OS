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
| Reporter | monthly | the team |

Each role's rules, what it never does and where a person decides are in [skills/seo-ai-search-desk/SKILL.md](skills/seo-ai-search-desk/SKILL.md).

## Try it

```bash
bash seo-ai-search-desk/examples/run-example.sh
```

It checks the team's starting job list (`skills/seo-ai-search-desk/templates/jobs.csv`): a named owner for every job, an approver for anything that writes, sends or spends, a cap on paid jobs and output that waits for review.

## Use it

1. Fill `skills/seo-ai-search-desk/templates/context.md`, or point the team at a [company-brain](../company-brain/) folder.
2. Edit the job list with your owners, approvers and times, and run the lint again.
3. Set up one role at a time in the agent app you use, test it on about ten records by hand, then schedule it.
4. Run the checks from the GTM-OS root:

```bash
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py robots --robots robots.txt
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py decay --pages pages.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py ctr --pages pages.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py cannibal --pairs pairs.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py clusters --serps serps.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py titles --crawl crawl.csv
python3 signal-engine/skills/signal-engine/scripts/answer_share.py report runs.csv --us "Your Co" --competitors "A,B"
```

## Disclaimer

Provided as is under GPL-3.0, with no warranty. The team drafts and proposes; a person approves every send, post, publish, CRM change and budget change. Follow each platform's rules and the email, data-protection and advertising-disclosure law where you operate. AI output can be wrong, so keep the human review steps. Not legal advice. Not affiliated with or endorsed by any tool vendor.
