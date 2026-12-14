# Source library

A checked list of 46 places to learn GTM Engineering from, plus three small tools built from what we took from them: an attribution model comparison, a signed-webhook self-test and rolling-window signal alerts.

**Where to look.** Each source has its URL, kind, best use, the stage it serves, a priority, its licence, any vendor tie, the date it was last checked and its status.

**How far to trust it.** A listing is not proof. Vendor benchmarks stay "reported" until your own data backs them, and code from a repository is untrusted until you have read it and run it on a small batch.

**One frame.** The GTM Engineering Handbook (the field guide) is the method. Every other source only adds a technique inside one of its five stages: Diagnose and define; Model and build intelligence; Design plays; Engineer, integrate and operate; Measure, learn and optimise. When a source disagrees with the field guide, the field guide wins until a test on your own data says otherwise.

> Please read the [Disclaimer](#disclaimer) before using this with real data.

## Try it in two minutes

Python 3, standard library only.

```bash
bash source-library/examples/run-example.sh
```

It checks the library, lists the sources due for a fresh look (the `due` step exits with code 3 on purpose when something is due), runs the webhook self-test, finds the one account that rolling windows catch and calendar weeks miss, and compares attribution models on the [campaign-dashboard](../campaign-dashboard/) sample data.

## Use it

```bash
S=source-library/skills/source-library/scripts
python3 -I $S/source_check.py validate             # columns, duplicate names or URLs, allowed values
python3 -I $S/source_check.py due                  # core and high every 30 days, the rest every 90
python3 -I $S/source_check.py list --stage 2       # sources for one stage, core and high first

python3 -I $S/attribution.py touches.csv deals.csv --account-col company_domain --date-col occurred_at
python3 -I $S/webhook_check.py selftest            # or: sign --secret S --body '{...}' to test your own receiver
python3 -I $S/window_alert.py visits.csv --threshold 3 --window 7 --targets targets.txt --compare-calendar
```

Every tool reads files and prints a result. None of them calls a CRM, a sequencer or a live webhook.

Or install the skill and ask your agent: *"Which sources should I read for signal scoring?"*, *"Compare attribution models on these exports"* or *"Test my webhook receiver."* See [skills/README.md](skills/README.md).

## Kinds of source, and how far to trust each

| Kind | Use it for | Trust it as |
|---|---|---|
| framework | the method: the field guide first, then frameworks that slot into a stage | a way of working to test, not proof of results |
| official-docs | how a tool works today: limits, cadences, credits | true for that tool on the date checked |
| playbooks | worked examples of a play | a starting spec to rebuild with your data |
| repository | code, skills and templates | untrusted code: read it, check the licence, run it on a small batch |
| operator | what working GTM engineers do now | one team's experience |
| case-study, course, directory | context, teaching and finding more | read vendor-written results as marketing |

Before a claim from any source reaches a deliverable or customer-facing copy, give it an evidence grade: Observed (you saw it in data), Heard (a buyer said it), Reported (someone else says it), Believed (nobody has checked). Believed never ships.

## Techniques taken from the sources, by stage

| Stage | Technique | Source |
|---|---|---|
| 2 Model and build intelligence | Evidence grades on every claim | Compound GTM (MIT) |
| 2 | Context-layer maturity levels and a blind-spot checklist; start from workflows, not documents | Weflow cheat sheet (vendor, ideas only) |
| 2 | Custom signals by snapshot diff; plain formulas for fields, AI only for free text | Clay University |
| 2 | Rolling-window signal counts, distinct visitor-days, one alert per window (`window_alert.py`); deanonymisation coverage maths | Ducktate |
| 2 | Product-qualified leads: scan for the usage threshold that predicts buying, keep fit and usage as separate axes, count usage by event time, send each alert once | Ducktate |
| 2 | Safe CRM sync runs: dry run, row-count guard, batches with backoff on rate limits, sync state saved only after a confirmed batch, raw payloads kept, money in cents, free-mail domains never used as company keys | Ducktate |
| 3 Design plays | Five reviewer lenses on copy: buyer, CFO, rival, inbox, buying committee | Compound GTM (MIT) |
| 3 | Partner lane: shared-account overlap for co-sell, install-to-activation funnel | Ducktate; cross-checked against a 2027 build-order post |
| 3 | Usage and credit pricing: value-metric test, idempotent metering, credit ledger, caps | Ducktate |
| 3 | Churn model built 45 days before renewal, time-based splits, precision in the top k, a flag for accounts already worked; QBR ROI discounted for value not yet realised | Ducktate |
| 4 Engineer, integrate and operate | Signed webhooks (HMAC over timestamp and body, 5-minute window), a fixed order of checks in the receiver, five-case self-test (`webhook_check.py`); change-only sync | Ducktate |
| 4 | OAuth with PKCE, encrypted tokens, token refresh under a per-account lock | Ducktate |
| 4 | Replay set before launch: a duplicate, a missing field, a conflicting owner and one expected failure | GTMhub GTM brain guide |
| 4 | Agent loop review: what it was told, what it touched, what it tried, what it checked, what it logged | LinkedIn post on how AI agents work |
| 4 | Guarded AI numbers: placeholders filled by code, verbatim quote checks, ID allowlists, transcripts treated as data | Ducktate |
| 5 Measure, learn and optimise | Attribution models side by side, each tied out to won revenue, reported as a range (`attribution.py`); a holdout decides | Ducktate |
| 5 | Funnel rates by cohort with right-censoring; a rule for when a holdout result is clear and when it is noise | Ducktate |
| 5 | Self-reported attribution ("how did you hear about us") coded by an evaluated AI step | Ducktate |

Cross-checked, not adopted as a new frame: a ten-part 2027 revenue-infrastructure build order maps onto stages 2 to 5 already. The only gap it showed was the partner lane.

## How the list was cleaned

- Duplicates by name or URL were merged and are caught by `validate`.
- Claims from a pasted list that did not hold up when read (repository and resource counts, a newsletter rebrand date) are marked `unverified` with a note, not repeated as fact.
- Sources run by agencies or vendors that sell what they recommend are marked in `vendor_tie`.
- Copy text or code only where the licence allows (MIT, Apache-2.0, CC0), with credit. "Not stated" or "all rights reserved" means link to it and write the idea in your own words, as this module does.

## Automations

A monthly check that lists sources due for a fresh look and exits with code 3 when something is due, so a scheduler can flag it. See [automations/README.md](automations/README.md).

## Credits

The method is the GTM Engineering Handbook by Jared Waxman. Techniques are written in our own words from: Ducktate's [Learn GTM Engineering](https://ducktate.com/learn/gtm-engineering/) course (all 12 lessons, read 2026-12-14; no licence stated, so ideas only); Revenue Puzzles' Compound GTM (MIT); Clay University's signals and custom signals docs; GTMhub's GTM brain guide; Weflow's revenue context layer cheat sheet; and Basia Kubicka's post on how AI agents work. The GTM Lab newsletter is by Alex Lindahl. Every source is linked in `sources.csv`; read the originals for the full material.

## Disclaimer

Provided as is under GPL-3.0, with no warranty. Sources change: a row is only as current as its `last_checked` date, and `unverified` means we could not confirm it. Listing a source is not an endorsement, and we are not affiliated with any of them. Attribution models are directional; use a holdout before moving budget. The webhook self-test checks the pattern, not your production receiver. All example data is made up.
