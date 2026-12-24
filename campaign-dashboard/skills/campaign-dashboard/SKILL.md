---
name: campaign-dashboard
description: Builds one read-only page that shows whether live GTM campaigns are working. Sourced pipeline, meetings and wins per play, each play's meeting rate against its holdout with an honest verdict, send health (bounces, replies, unsubscribes, spam complaints against limits), failed runs, spend against budget and changes waiting for approval. Works from a SQLite or DuckDB warehouse or plain CSV exports. Use when the user asks for a campaign dashboard, whether outbound or a play is working, campaign health, or a weekly results page.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.1.0"
  part-of: gtm-os
---

# Campaign dashboard

A team running several plays needs one page that answers three questions without a meeting: is it making money, is each campaign healthy, and is the system behind it working. This skill builds that page from data you already export. It reads; it never writes to a CRM, a sequencer or any live tool.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which plays are live, and does every touch, meeting and opportunity carry a `play_id`? Without one, the page can't credit a play.
2. Where do touches come from (sequencer, LinkedIn log, CRM activity export) and can they be exported daily as CSV?
3. Is any play holding accounts out (10 to 20% is common)? Without a holdout, the page shows activity, not proof.
4. What monthly budget should spend be shown against, and who decides to pause a play?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

Check which tools are connected and verified (a read-only call worked) and which are only named, and say which. Work from a CSV export when nothing is verified.

## Steps
1. Get the data into one folder, or a warehouse: `touches.csv` (required: play_id, company_domain, channel, direction, outcome, occurred_at), and if available `deals.csv`, `runs.csv`, `assignments.csv`. Outcomes are `sent`, `bounced`, `replied_positive`, `replied_negative`, `unsubscribed`, `complaint`, plus `meeting_booked`.
2. Build it: `python3 scripts/dashboard.py build --csv-dir exports/ --client "Name" --days 90 --budget-usd 500 --play-names plays.csv --out dashboard.html --json summary.json`. With a warehouse, pass the file in place of `--csv-dir`.
3. Set limits per client: `python3 scripts/dashboard.py config --out dashboard.json`, edit, then add `--config dashboard.json`. Defaults: spam complaints watch at 0.08% and stop at 0.1%; bounces 2% and 5%; unsubscribes 1% and 2%; no status under 50 sends. Bounce and unsubscribe limits are starting points, not rules.
4. Open the page and read it with the owner. A play at Stop is a decision for its owner (pause, fix the list, change the copy), not something the agent changes.
5. To run it daily, use `../../automations/daily.sh`. Scheduling it, posting to Slack and hosting the page each need the owner's yes. The page holds pipeline and customer names, so host it only behind a login or password.

## How to read it
- **Lift** compares accounts that got the play with held-out accounts. It says "Too early to call" until both groups are big enough to trust the gap (about 16·p(1−p)/d² accounts per group, where p is the base rate and d the gap), and it warns when a held-out account got outbound anyway.
- **Sourced pipeline** counts opportunities created in the window with the play's id. Influence from other plays is not added in, so nothing is counted twice.
- **Cost per meeting** is tool and data spend from `runs.csv`, not people's time. Say so when you quote it.

## Files
- `scripts/dashboard.py`: `build` (the page, optional JSON summary and a `--fail-on stop` gate that exits 2) and `config` (default limits). Standard library only. Run with `--help`.
- `templates/metrics.json`: one definition per metric, shown in the page footer. Edit it to match how your team counts.
