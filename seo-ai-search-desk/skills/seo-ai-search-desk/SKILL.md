---
name: seo-ai-search-desk
description: "Use when a team wants monthly search work run on its own exports: a technical audit ranked by clicks at stake, checking whether AI crawlers can reach the site, keyword clusters and gaps, content briefs, refreshing pages that lost clicks, titles and descriptions, internal links, sites that link to competitors and not to you, structured data, being named in AI answers, or a monthly search report. For getting videos cited use video-ai-search."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# Search and AI search desk

Search work drowns in warnings. This desk ranks everything by clicks at stake, changes one thing at a time so the result can be read a month later, and treats AI answers as a second results page with its own weekly check.

**Use another skill when:** the answer is a video (video-ai-search), you only want the weekly check of who AI assistants name (signal-engine), or the pages to fix are ad landing pages (awareness-funnel-map).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which search console property and crawler, and which keyword tool?
2. Which questions do buyers ask AI assistants about your category?
3. Who approves site changes, redirects and robots.txt edits?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Auditor | monthly | content desk |
| Keyword desk | monthly | content desk |
| Content desk | weekly | a person to approve |
| AI search desk | weekly | content desk |
| Link desk | quarterly | a person to approve |
| Reporter | monthly | the team |

## Role rules
### Auditor
- Each issue is listed with the search clicks riding on the pages it affects; crawler access is confirmed in the server or CDN log, since the robots file alone can mislead (`references/five-steps.md`, step 1).

### Keyword desk
- Keywords share a page when they share results; extend a ranking page before creating one.

### Content desk
- Refresh only what aged; titles and descriptions changed alone; three to five internal links per round; structured data only for what a visitor sees, and no FAQ markup for looks (Google stopped showing it in May 2026); pattern pages only with unique data.

### AI search desk
- The same questions asked every week, citations logged; each flagged question gets an answer-first section on the page that should own it, or a video answer. Reports counts, never a reason it can't see.

### Link desk
- Lists the sites that link to two or more competitors and not to you, opens each page, matches it to something you really have, and drafts a pitch for the ten a person picks (`references/link-gaps.md`). No payment, no swaps, no pitch without something to offer.

### Reporter
- Two equal windows, the biggest movers with the reason the data shows, results of last month's changes, and three fixes.

## What you hand over
- The monthly list: every issue with the clicks riding on it, highest first, and the three to fix now. `examples/monthly-read.md` is a finished one.
- Briefs and rewrites, one change per page so the result can be read next month, waiting for a yes.
- Weekly: which buyer questions name you, name a competitor, or cite a page you could appear on.
- Quarterly: sites worth asking for a link, what each page links to and why, what you can offer, and up to ten pitches waiting for a yes.

## If something is missing
- No search console access: no ranking by clicks. List the issues and say which can't be ranked.
- Fewer than two equal windows of data: report the state, not a trend.
- A page has too few clicks to judge a change (under about 50 a month): change it, but don't claim a result.
- You can't fetch a page as the bot: say "allowed by robots.txt, not confirmed".

## Before anyone is written to
A pitch for a link or an interview goes to someone outside your company, so it follows the same rules as any first message. Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS"   # a first email: who is writing, and a way to say no
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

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

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Change robots.txt, a redirect, a noindex or a published page without a yes.
- Buy links or trade them in bulk.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/five-steps.md`: how to do each step, the crawler test, the brief, the refresh, structured data today, and the report's shape.
- `references/link-gaps.md`: the list, what to offer each kind of page, the pitch, and what Google calls link spam.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: search, crawl, link and AI-answer exports and one monthly read. All made up.
- `scripts/`: `seo_checks.py`, `answer_share.py`, `outreach_guard.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
