---
name: linkedin-lead-filter
description: "Use when a list of LinkedIn prospects (a Sales Navigator, CRM or data-provider export) needs cleaning, deduplicating, screening against customers and opt-outs, scoring for company fit, role fit and dated buying signals, and ranking for review. It prepares the queue; to write the messages use linkedin-draft-outreach, and to run the whole motion use linkedin-sdr-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# LinkedIn Lead Filter

Turn an authorised prospect export into a transparent, prioritised review queue. Read the SDR brief and company brain before scoring.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which list should be cleaned (paste it or name the file), for which campaign, and where did it come from?
2. Who must be held back (customers, open deals, competitors, opt-outs, people contacted lately), where is that list, and how long is the cooldown?
3. What makes a company and a person a fit: your own score card, or the starter one in this skill?
4. Who approves the scoring and the ranked list?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## Workflow

1. Inspect columns and sample rows; preserve original row IDs and input data.
2. Normalise names, domains, titles, locations and profile URLs. Deduplicate on stable identifiers.
3. Apply hard suppression first: opt-outs, excluded accounts, customers where excluded, competitors, conflicting active opportunities, duplicate people and contacts inside the agreed cooldown.
4. Score **company ICP fit** and **persona fit** separately using the campaign's documented rubric. Never invent a scoring criterion.
5. Research buying signals using `references/buying-signals.md`. Each signal needs a source URL, event date, evidence confidence and factual summary.
6. Use `scripts/signal_score.py` for freshness-adjusted signal scoring. Do not confuse signal strength with ICP fit or buying intent.
7. Rank qualified leads only after the campaign owner approves dimension weights. Explain exclusions and low-confidence records.
8. Sample-check the top, middle and bottom of the ranked list against original evidence.

## Output fields

Preserve original columns and add: `fit_score`, `persona_score`, `signal_score_0_100`, `priority`, `signal_type`, `signal_summary`, `source_url`, `observed_at`, `confidence`, `exclusion_reason`, `review_status`.

## Scoring guidance

If the campaign has no rubric yet, propose this one, have the campaign owner approve it, and keep it fixed for the batch:

| Company fit | Points | Persona fit | Points |
|---|---:|---|---:|
| Industry on the ICP list | 30 | Owns the problem (title answers for it) | 50 |
| Size and stage in range | 25 | Reports to the owner, or leads the team that has it | 25 |
| Country you can sell to | 20 | Function matches | 25 |
| Business model matches | 15 | Seniority you can start a conversation with | 25 |
| No disqualifier found | 10 | Title confirmed on a source in the last 12 months | 0, or hold the record if not |

Count one of the first two persona rows, never both, so the most a person can score is 100. An unknown is 0 with a note, never a guess.


- Company fit: documented industry, size, stage, geography and business-model criteria.
- Persona fit: role, seniority, function, buying-group relevance.
- Signal score: evidence-backed, freshness-adjusted events only.
- Confidence: high / medium / low, with low-confidence signals excluded from personalisation.
- Missing evidence is not a positive signal. Do not award points for guessed intent.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Run the signal score

```bash
python3 scripts/signal_score.py examples/signal-evidence.csv --as-of 2026-12-21 --out /dev/null   # give --out a real file; leave --as-of off for today
```

It keeps the strongest signal of each type, fades it by age, ignores rows with no link, no date or low confidence, and returns 0 to 100 per prospect. `examples/filtered-queue.md` shows a finished queue with its exclusions.

## If something is missing

- No customer, open-deal or opt-out list: rank nothing for outreach. Return the cleaned list marked "not screened" and ask for it.
- Two rows could be the same person (same name and company, different links): put both in a review list. Don't merge on a guess.
- No signal found: the record stays, ranked on fit alone, with "no signal" in the reason.

## Guardrails

Use only authorised exports, licensed data providers and public professional information within applicable terms. No scraping, restricted-profile access or sensitive-trait targeting. Keep only data necessary for the play. This skill prepares a queue; it does not contact anyone or write to a CRM.
