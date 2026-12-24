---
name: linkedin-campaign-retro
description: "Use when a LinkedIn campaign has run for a while and someone asks how it did, why acceptances, replies or meetings are low, or what to change next: checks the numbers, finds the first step that drops, and proposes one controlled experiment. For a rolling rating of every week against your own history use own_history.py in growth-plays; for a dashboard across channels use campaign-dashboard."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# LinkedIn Campaign Retro

Analyse supplied tracker exports or aggregate campaign metrics. Separate observed results from hypotheses; small samples are directional, not proof.

`examples/readout.md` is a finished one.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which campaign, which period and which segment?
2. Where are the numbers: a tracker export, or counts for invites, accepts, replies, positive replies and meetings?
3. What was the goal, and what counts as a positive reply here?
4. What changed while it ran (list, sender, message, volume), and who decides on the next experiment?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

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

Start with the script when there is a tracker in the `li_queue.py` layout:

```bash
python3 scripts/li_queue.py stats examples/tracker.csv
```

**What each drop usually means**

| First weak step | Look at | Usual fix |
|---|---|---|
| Acceptances under about 25% of invites | who was picked, the sender's profile, the note | narrower list before a new note |
| Accepted, no reply | the first message | ask about their work, not your product |
| Replies, few positive | the angle | it interests people who don't buy |
| Positive, no meeting | the ask, the wait | answer the same day, offer two times |
| Meetings, no opportunity | fit | the filter let the wrong people in |

**How many is enough?** To see a real difference between two versions, each needs about 16 x p x (1 - p) / d² people, where p is the usual rate and d the change you hope for. Going from 10% to 15% replies needs about 576 people each. Below that, call it a hint.

## Output

- Executive readout.
- Data-quality notes.
- Funnel table with counts and rates.
- Segment comparison where valid.
- Three evidence-backed findings.
- One prioritised experiment and stop conditions.
- Next-review checklist.

Do not fabricate benchmarks or compare incompatible campaigns. Do not increase volume to compensate for poor relevance. Never change live campaign rules, send messages or write to a CRM without explicit approval.
