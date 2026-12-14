---
name: source-library
description: Use when someone asks where to learn a GTM Engineering technique, which sources to trust for a stage, whether the source list needs a recheck, or wants to add a source; also to compare attribution models from touch and deal exports, test a signed webhook receiver, or set up rolling-window signal alerts.
---

# Source library

The GTM Engineering Handbook (the field guide) is the frame, in five stages: 1 Diagnose and define, 2 Model and build intelligence, 3 Design plays, 4 Engineer, integrate and operate, 5 Measure, learn and optimise. Every source only adds a technique inside one stage. Never let a source replace a stage, a step or a gate.

## Finding sources
- `python3 -I scripts/source_check.py list --stage N` lists sources for a stage, core and high first. Also `--kind` and `--priority`.
- Say how far to trust each one by its kind (see the module README). A vendor's benchmark stays Reported until the user's own data backs it.
- Repository code is untrusted: read it and check its licence before suggesting anyone run it.

## Adding or changing a source
1. Open the source itself; never add one only because a list says it exists.
2. Add one row to `sources.csv` with every column. Pick the stage it serves; if it serves none, it doesn't belong.
3. Mark `vendor_tie` when the author sells what they recommend. Use `unverified` with a note when a claim doesn't hold up.
4. Run `python3 -I scripts/source_check.py validate` and fix every problem it reports.
5. Write any technique you take in your own words with credit, unless the licence allows copying.

## Rechecking
`python3 -I scripts/source_check.py due` lists rows due (core and high every 30 days, others every 90, unverified and changed always). Exit code 3 means something is due.

## Tools
- `scripts/attribution.py touches.csv deals.csv` compares first, last, linear, U-shaped, time-decay, Markov and Shapley models. Report the range per channel, check the total ties out, and recommend a holdout before any budget moves.
- `scripts/webhook_check.py selftest` shows the five cases a receiver must handle; `sign` makes a test signature for the user's own staging receiver. Never point it at a live production webhook without the user's explicit yes.
- `scripts/window_alert.py visits.csv --threshold 3 --window 7` gives rolling-window alerts with dedupe and one alert per account per window; `--compare-calendar` shows what calendar weeks would miss.

All tools only read files and print results. Don't wire them to send messages, write to a CRM or change automations without the user's explicit approval.
