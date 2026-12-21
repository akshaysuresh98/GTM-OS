---
name: seo-ai-search-desk
description: "Search and AI-search work in five steps: audit (technical issues ranked by clicks at stake, AI crawler access), keywords (clusters by shared results, gaps competitors prove), content (briefs, decay refreshes, titles and descriptions, internal links, structured data, pages from a pattern), AI search (question lists, answer-first sections, video answers, citation and mention gaps) and the monthly read over two equal windows. Use when a team wants the work an agency bills for each month, run on its own data."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Search and AI search desk

Search work drowns in warnings. This desk ranks everything by clicks at stake, changes one thing at a time so the result can be read a month later, and treats AI answers as a second results page with its own weekly check.

## Start by asking
1. Which search console property and crawler, and which keyword tool?
2. Which questions do buyers ask AI assistants about your category?
3. Who approves site changes, redirects and robots.txt edits?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Auditor | monthly | content desk |
| Keyword desk | monthly | content desk |
| Content desk | weekly | a person to approve |
| AI search desk | weekly | content desk |
| Reporter | monthly | the team |

## Role rules
### Auditor
- Each issue is listed with the search clicks riding on the pages it affects; crawler access is confirmed by actually fetching pages as each bot, since the robots file alone can mislead.

### Keyword desk
- Keywords share a page when they share results; extend a ranking page before creating one.

### Content desk
- Refresh only what aged; titles and descriptions changed alone; three to five internal links per round; structured data only for what a visitor sees; pattern pages only with unique data.

### AI search desk
- The same questions asked every week, citations logged; video answers with the answer in the first minute and corrected captions.

### Reporter
- Two equal windows, the biggest movers with the reason the data shows, results of last month's changes, and three fixes.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py robots --robots robots.txt
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py decay --pages pages.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py ctr --pages pages.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py cannibal --pairs pairs.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py clusters --serps serps.csv
python3 growth-plays/skills/growth-plays/scripts/seo_checks.py titles --crawl crawl.csv
python3 signal-engine/skills/signal-engine/scripts/answer_share.py report runs.csv --us "Your Co" --competitors "A,B"
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Change robots.txt, a redirect, a noindex or a published page without a yes.
- Buy links or trade them in bulk.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
