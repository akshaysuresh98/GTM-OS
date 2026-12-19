---
name: linkedin-campaign-retro
description: Analyse LinkedIn SDR campaign results, validate funnel metrics, diagnose bottlenecks and propose a measurable controlled experiment.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.1.0"
  part-of: gtm-os
---

# LinkedIn Campaign Retro

Analyse supplied tracker exports or aggregate campaign metrics. Separate observed results from hypotheses; small samples are directional, not proof.

## Inputs

Campaign period, target segment, eligible prospects, reviewed leads, invites sent, accepts, replies, positive replies, meetings booked/held, opportunities and wins where available. Include segment and time breakdowns when available.

## Analysis

1. Validate date ranges, definitions, duplicates, missing values and denominator consistency.
2. Build the funnel: eligible → reviewed → sent → accepted → replied → positive reply → meeting → opportunity → win.
3. Calculate rates with explicit denominators and counts. Mark small samples.
4. Segment by ICP tier, persona, signal type/freshness, message variant and sender only when sample size supports comparison.
5. Identify the earliest meaningful drop-off; do not optimise downstream stages while upstream data is unreliable.
6. Review qualitative evidence: rejection reasons, questions, positive-reply themes and lint failures.
7. State likely causes as hypotheses with evidence and confidence.
8. Recommend one primary experiment at a time: hypothesis, single variable, cohort, success metric, guardrail, sample-size caveat and review date.

## Output

- Executive readout.
- Data-quality notes.
- Funnel table with counts and rates.
- Segment comparison where valid.
- Three evidence-backed findings.
- One prioritised experiment and stop conditions.
- Next-review checklist.

Do not fabricate benchmarks or compare incompatible campaigns. Do not increase volume to compensate for poor relevance. Never change live campaign rules, send messages or write to a CRM without explicit approval.
