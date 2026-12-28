---
name: signal-dm-system
description: "Use when a team wants LinkedIn DMs that only go to people who just did something (commented on a post, engaged with a competitor, changed jobs), or asks for a lead scorecard, a first DM per signal, a day 3, 7 and 14 follow-up, or answers to interested, not now and not a fit. For a five-agent team on one lead table use linkedin-sales-team; for email as well use signal-engine."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Signal DM system

Never message a cold list. Score each person who just did something, write to the ones who clear the bar, and follow up three times with something new each time.

**Use another skill when:** one person or a small list needs a whole LinkedIn motion with voice, queue and retrospectives (linkedin-sdr-team), several agents share one lead table (linkedin-sales-team), or email is the main channel (signal-engine).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which signals matter (commenters, competitor engagers, job changers)?
2. What points does each scorecard question earn in your market?
3. Who approves every message?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Signal finder | daily | scorer |
| Scorer | per person | writer, at the bar or above |
| Writer | per person | a person to approve |
| Follow-ups and replies | daily | a person to approve |

## Role rules
### Signal finder
- Every person with the event, its link and its date. Three events count: a comment (on your post, or on another post about the problem you solve), engagement with a competitor's post, and a new job in the last 90 days. A like alone is weak: keep it, and let the scorecard decide.
- Leaves out customers, open deals, competitors' staff, anyone on the never-contact list and anyone messaged in the past 90 days before anyone is scored.

### Scorer
- Asks the eight yes/no questions in `references/scorecard.md` and adds the points: 70 or more gets a DM, 50 to 69 is parked until a new event, under 50 is dropped. Keeps the points fixed for a month so weeks can be compared.

### Writer
- Takes the shape for that signal from `references/messages.md`: what they published or what changed, then one question about how they do the work. Under 300 characters, no link, no pitch, no mention of having watched them.

### Follow-ups and replies
- Follow-ups on day 3, 7 and 14 after the first message, each with an angle not used yet; a reply stops them at once. Interested, not now and not a fit each get the short answer in `references/messages.md`.

## What you hand over
- For each person at 70 or more: the event with its link and date, the eight answers with points, the message, the three follow-ups and what to say to each kind of answer. `examples/scored-lead.md` is a finished one.
- For everyone else: one line with the score and why they are parked or dropped, so nobody scores them again next week.
- The lead table, up to date, with who is due today.

## If something is missing
- No link or no date for the event: it isn't a signal. Leave the person out and say so.
- You can't answer a scorecard question from what is public or in the CRM: score it 0 and write "not found". Never guess in the person's favour.
- No approved proof: write without proof. No approver named: stop after the drafts and ask who approves.
- The CRM can't be checked for customers and open deals: list the people as "not screened" and hold every message.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--today` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/lead_tracker.py check --tracker examples/leads.csv --never examples/never.csv --waits 3,4,7 --today 2026-12-21   # who is due on day 3, 7 and 14; reused angles; never-contact
python3 scripts/draft_gate.py check examples/dm.txt --type linkedin --proof examples/proof.md      # length, one question, no link, no unsourced figure
python3 scripts/draft_gate.py check examples/invite-note.txt --type note                           # an invite note: under 200 characters
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Message anyone below the scorecard bar or on the never-contact list.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/scorecard.md`: the eight questions, their points, the bar and how to calibrate it.
- `references/messages.md`: what to write for each signal, the three follow-ups and the answers.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: a lead table, drafts and one lead worked from event to follow-up. All made up.
- `scripts/`: `lead_tracker.py`, `draft_gate.py` (uses `slop_check.py`), `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
