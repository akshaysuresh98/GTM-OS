---
name: video-ai-search
description: "Get cited by AI assistants through video in seven steps: list the questions buyers ask assistants (prompts to win, not keywords), make one full-length video per question, give the answer and the product name aloud in the first minute, correct the captions by hand, name chapters after the questions and restate the answer in the description, appear on other channels however small, and ask the same questions every week to see who gets cited. Use when a team wants AI answers to cite its videos."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Video for AI search

AI assistants read video transcripts, so a video built around one question, answered early and captioned correctly, can be cited. A weekly check of the same questions shows whether it works.

## Start by asking
1. Which questions do buyers ask assistants?
2. Who presents, and which channel?
3. Which other channels could host you?
4. Who approves publishing?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Question finder | monthly | video planner |
| Video planner | per question | a person to approve |
| Caption and chapter desk | per video | a person to approve |
| Citation checker | weekly | the team |

## Role rules
### Question finder
- A list of prompts to win, each phrased as a buyer would ask it.

### Video planner
- One real, full-length video per question; the answer and product name said in the first minute.

### Caption and chapter desk
- Captions corrected by hand; chapters named after the questions; the description restates the answer.

### Citation checker
- The same questions every week in each assistant; who is named and which videos or pages are cited, logged.

## Checks
```bash
python3 signal-engine/skills/signal-engine/scripts/answer_share.py template questions.txt --runs 3 --engines chatgpt,perplexity --out runs.csv
python3 signal-engine/skills/signal-engine/scripts/answer_share.py report runs.csv --us "Your Co" --competitors "A,B"
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
