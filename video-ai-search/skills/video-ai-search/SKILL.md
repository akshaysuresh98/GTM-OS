---
name: video-ai-search
description: "Use when a team wants AI assistants (ChatGPT, Gemini, Perplexity, Google's AI answers) to cite its videos: choosing buyer questions to answer on video, planning a full-length video per question, scripting the first minute, fixing captions, chapters and descriptions, pitching other channels, or checking weekly who gets cited. For written pages and technical search work use seo-ai-search-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Video for AI search

Trackers published in 2026 put YouTube among the sources AI answers cite most, nearly always full-length videos, and the share moved a lot from month to month. So treat it as a bet worth measuring: build a video around one question, answer it early, get the words around it right, and check the same questions every week.

**Use another skill when:** the answer should be a web page, or the problem is crawling, rankings or titles (seo-ai-search-desk), or the videos are short social clips (ugc-team).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which questions do buyers ask assistants?
2. Who presents, and which channel?
3. Which other channels could host you?
4. Who approves publishing?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Question finder | monthly | video planner |
| Video planner | per question | a person to approve |
| Caption and chapter desk | per video | a person to approve |
| Citation checker | weekly | the team |

## Role rules
### Question finder
- A list of prompts to win, each phrased as a buyer would ask it, with where the question was heard. Ten at most. Drops any the product can't answer honestly.

### Video planner
- One real, full-length video per question; the answer and product name said in the first minute; the rest shows it. Follows the plan in `references/seven-steps.md`.

### Caption and chapter desk
- Captions corrected by hand, product and people names first; chapters named after the questions; the description restates the answer in two sentences.

### Citation checker
- The same questions every week in each assistant, three fresh chats each; who is named and which videos or pages are cited, logged. Reports counts, never a reason it can't see.

## What you hand over
- Per question: a one-page video plan with the first minute scripted, the caption fix list, chapters and description, waiting for a yes. `examples/video-plan.md` is a finished one.
- Weekly: the citation report, with which question to work on next.
- A list of other channels worth appearing on, with why, and a pitch draft for each.

## If something is missing
- No list of real buyer questions: take them from calls, tickets and forum threads, with the source. Mark invented ones "guess" and answer the sourced ones first.
- The honest answer isn't your product: say so in the video, or drop the question.
- Nobody can ask the assistants by hand each week: ask fewer questions, not fewer runs. Automate only where the assistant's terms allow it and the owner said yes.
- The product name comes out wrong in the captions: fix the captions before publishing, not after.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/answer_share.py template examples/buyer-questions.txt --runs 3 --engines chatgpt,perplexity --out /dev/null   # makes the blank run sheet; give --out a real file
python3 scripts/answer_share.py report examples/answer-runs.csv --us Tallowmere --competitors "Kestrel Spend,Arbolt" --previous examples/answer-runs-last-week.csv
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/seven-steps.md`: the seven steps, the first-minute script, captions, chapters, description, guest pitches and the weekly check.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: a finished video plan, buyer questions and two weeks of runs. All made up.
- `scripts/`: `answer_share.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
