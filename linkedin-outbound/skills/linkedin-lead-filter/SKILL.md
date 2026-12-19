---
name: linkedin-lead-filter
description: Clean, deduplicate, qualify and prioritise LinkedIn prospects using a documented ICP rubric and sourced buying signals. Use for prospect CSV intake and lead scoring.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.1.0"
  part-of: gtm-os
---

# LinkedIn Lead Filter

Turn an authorised prospect export into a transparent, prioritised review queue. Read the SDR brief and company brain before scoring.

## Workflow

1. Inspect columns and sample rows; preserve original row IDs and input data.
2. Normalise names, domains, titles, locations and profile URLs. Deduplicate on stable identifiers.
3. Apply hard suppression first: opt-outs, excluded accounts, customers where excluded, competitors, conflicting active opportunities, duplicate people and contacts inside the agreed cooldown.
4. Score **company ICP fit** and **persona fit** separately using the campaign's documented rubric. Never invent a scoring criterion.
5. Research buying signals using `linkedin-sdr-team/references/buying-signals.md`. Each signal needs a source URL, event date, evidence confidence and factual summary.
6. Use `linkedin-sdr-team/scripts/signal_score.py` for freshness-adjusted signal scoring. Do not confuse signal strength with ICP fit or buying intent.
7. Rank qualified leads only after the campaign owner approves dimension weights. Explain exclusions and low-confidence records.
8. Sample-check the top, middle and bottom of the ranked list against original evidence.

## Output fields

Preserve original columns and add: `fit_score`, `persona_score`, `signal_score_0_100`, `priority`, `signal_type`, `signal_summary`, `source_url`, `observed_at`, `confidence`, `exclusion_reason`, `review_status`.

## Scoring guidance

- Company fit: documented industry, size, stage, geography and business-model criteria.
- Persona fit: role, seniority, function, buying-group relevance.
- Signal score: evidence-backed, freshness-adjusted events only.
- Confidence: high / medium / low, with low-confidence signals excluded from personalisation.
- Missing evidence is not a positive signal. Do not award points for guessed intent.

## Guardrails

Use only authorised exports, licensed data providers and public professional information within applicable terms. No scraping, restricted-profile access or sensitive-trait targeting. Keep only data necessary for the play. This skill prepares a queue; it does not contact anyone or write to a CRM.
