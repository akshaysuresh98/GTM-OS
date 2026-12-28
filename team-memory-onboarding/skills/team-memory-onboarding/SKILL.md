---
name: team-memory-onboarding
description: "Use when a team adds a shared AI teammate or agent and wants it to learn the business before it writes: teaching it from the website, checking what it learned (offer, ICP, competitors, positioning, voice), then letting it find buyers and draft outreach, and only then switching on a morning routine. For a full folder of sourced context use company-brain; for the sales memory it fills use sales-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Team memory onboarding

The memory is only as good as its first lesson. Teach it from the website, correct what it got wrong, and only then let it find buyers and draft outreach.

**Use another skill when:** you already have a filled company brain (go straight to signal-engine or sales-brain), or the team needs owners, review dates and rules for its context rather than a first set-up (company-brain).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which website and CRM does it learn from?
2. Who checks the five memory blocks?
3. Where does the morning list post, and who approves outreach?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Learner | once, then monthly | a person to correct |
| Finder | each morning once approved | researcher |
| Researcher and writer | per buyer | a person to approve |

## Role rules
### Learner
- Drafts five memory blocks (offer, ICP, competitors, positioning, voice), at most six lines each, every line marked confirmed, from the website, or guess, and lists what it couldn't find. Uses the messages in `references/four-messages.md`.

### Finder
- Starts only after a person corrected the memory blocks; ten buyers the first time, each with a dated reason and a link. A person marks each one yes or no; the noes become rules.

### Researcher and writer
- Research note and draft per buyer, in the corrected voice. The first three drafts go one at a time, and each correction goes into the voice block before the next.

## What you hand over
- Five memory blocks, each line marked confirmed, from the website, or guess, with what it couldn't find. `examples/first-memory.md` shows the first draft and the corrected one.
- A first list of ten buyers and three drafts, for a person to judge.
- The morning post, switched on only after a person said the list looks right.

## If something is missing
- The website says little (new product, one page): ask for a sales deck, a proposal or two call recordings. Don't fill the gaps from similar companies.
- Nobody corrects a block within two days: remind them once and keep the finder off. An uncorrected block is a guess.
- The person changes a fact the website still shows: their word goes in the memory, and the website goes on a list to fix.
- No CRM or list of customers: ask for the names to skip before the first ten buyers go out.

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
python3 scripts/brain_scaffold.py check --kind sales --dir templates/team-memory         # exit 1: the empty layout still has everything to fill
python3 scripts/draft_gate.py check examples/first-draft.txt --type first-email --proof examples/proof.md
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Start the morning routine before the memory blocks were corrected.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/four-messages.md`: the four messages word for word, the five blocks, the test before the morning routine and the shape of the morning post.
- `templates/team-memory/`: the empty memory folder. Copy it, or lay out a new one with `scripts/brain_scaffold.py make --kind sales --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule (keep it off until message four is done).
- `examples/`: a first memory before and after correction, and a first draft. All made up.
- `scripts/`: `brain_scaffold.py`, `draft_gate.py` (uses `slop_check.py`), `schedule_check.py`. Python 3, standard library only; `--help` lists options.
