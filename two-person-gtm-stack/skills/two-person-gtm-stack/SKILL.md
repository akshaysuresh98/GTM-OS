---
name: two-person-gtm-stack
description: "Use when one or two people run outbound and content together and want a shared operating rhythm: daily signal checks, enrichment, fit-times-intent scoring, a five-step sequence, a Friday results log, a content calendar aimed at the same accounts, and handing warm engagers back to outbound. For bigger agent teams use lean-gtm-team or full-funnel-sales-team; for the signal and drafting engine alone use signal-engine."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Two-person GTM stack

Two roles, one loop: the GTM engineer finds and works accounts; the content engineer makes those accounts already know you; whoever engages twice comes back to outbound as a warm signal.

**Use another skill when:** you want agents for proposals, pipeline and CRM too (lean-gtm-team), a twelve-role sales set-up (full-funnel-sales-team), or only signals and drafts (signal-engine).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who plays each role?
2. Which signals and enrichment sources?
3. Which topics does the content calendar own?
4. Who approves sends and posts?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| GTM engineer | daily | content engineer and a person |
| Content engineer | weekly | GTM engineer and a person |

## Role rules
### GTM engineer
- Signals daily with links and dates; enrichment with checked emails only, naming the champion and the budget owner; fit times intent decides order (0 to 5 each, 15 or more is worked now); the five-step sequence in `references/routines.md`; its results logged every Friday.

### Content engineer
- A monthly calendar aimed at the accounts being worked; anyone who engages twice in 30 days goes back to the GTM engineer as a warm signal, with what they said, the same day.

## What you hand over
- Each morning: the accounts worth working today, best first, with fit, intent, the reason and the drafts waiting for a yes.
- Each Friday: one row in the log and one sentence on what to change. `examples/one-week.md` is a finished week.
- Each month: a calendar where every post names the accounts it is for.

## If something is missing
- Only one person: they hold both roles. Do signals and sequences in the morning, content on two fixed days, and halve the account list.
- No verified email: LinkedIn or phone only. A guessed address is never used.
- Fewer than five weeks of history: rate against targets you write down first (`--targets`), not against a feeling.
- Nobody can say who engaged with a post: hand back only people who commented or replied.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS"   # a first email: who is writing, and a way to say no
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/step1-email.txt --type first-email --proof examples/proof.md
python3 scripts/draft_gate.py check examples/step2-linkedin.txt --type linkedin --proof examples/proof.md
python3 scripts/own_history.py rate --history examples/friday-log.csv --current examples/this-week.csv         # exit 1: replies are fine, few are positive
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/routines.md`: the six routines, the scoring scales, the five steps with timing, the log and the hand-off rule.
- `templates/friday-log.csv`, `templates/context.md`, `templates/jobs.csv`: the log, what every role reads, and the starting schedule.
- `examples/`: one week, two drafts and a log. All made up.
- `scripts/`: `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
