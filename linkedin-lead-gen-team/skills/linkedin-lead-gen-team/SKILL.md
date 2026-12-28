---
name: linkedin-lead-gen-team
description: "Use when building a LinkedIn-first lead generation system with agents: ICP, signals, a scored daily list, verified contact data, research, invite notes, first messages, two follow-ups, reply sorting, tiered call booking, giveaway posts that feed it, and a Monday report. For a five-agent version on one lead table use linkedin-sales-team; for email and LinkedIn together use full-funnel-sales-team; for replies only use linkedin-inbox-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# LinkedIn lead gen team

Cramming lead generation into a single assistant tends to flatten every message to the middle. This setup gives a dozen agents one job each under a single principle: no lead hears from us until there's a genuine reason for them to answer. A person approves each note, message and booking.

**Use another skill when:** five roles are enough (linkedin-sales-team), one person runs it with voice work and a queue (linkedin-sdr-team), or replies are the bottleneck (linkedin-inbox-team).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What does the product do, for whom, at what price, and who are the three to five best customers?
2. Which lead database, enrichment sources and DM tool do you use, and where is the CRM (or sheet)?
3. Who fits for a call: what counts as tier 1, 2 and 3?
4. Who approves messages, and in which channel?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Step | Role | Hands to |
|---|---|---|
| Find | ICP builder | everyone (the ICP card) |
| Find | Signal finder | list builder |
| Find | List builder | enricher |
| Find | Enricher | researcher |
| Reach | Researcher | note writer |
| Reach | Note writer | first message, once they accept |
| Reach | First message | follow-ups after 24 hours, or reply handler |
| Reach | Follow-ups | reply handler |
| Convert | Reply handler | call booker for the interested |
| Convert | Call booker | the CRM and the team |
| Feed | Giveaway posts | signal finder (every commenter is a signal) |
| Learn | Reporter | the team, every Monday |

## Role rules
### List builder
- Sources in order: strong and medium signals first, then the lead database with the ICP filters (three to five real title variations, a tight size range, one vertical and region per list).
- Removes customers, open deals, anyone already talked to or marked do-not-contact, and duplicates before scoring.
- Scores each person on eight yes-or-no questions out of 100 (owns the problem 20, company in ICP 20, new role 10, hiring for it 10, just raised 10, engages with posts about the problem 15, engages with a competitor 10, a title filter would have missed them 5). Keep the questions fixed for a month so weeks compare.
- Up to 50 a day at 80 or more; the rest parked with the reason and rescored when a new signal appears. Checks 10 to 15 by hand on day one; more than 20% off means the ICP card is wrong. Never lowers the bar to fill the list.

### Enricher
- Runs sources in order, verifies every email, marks verified, catch-all or not found; catch-all only with the team's OK; no pattern-built addresses; mobiles tied to the person only.

### Researcher
- One true detail per lead: specific to them, recent, linkable, close to the problem. Sources in order: what they wrote, what they changed, what the company says, your CRM history (a past "not now" changes the message). No detail, the lead is parked with the reason.

### Note writer
- A brief invite of 200 characters at most, built around the researched detail, with no pitch, link or request, not opening with "I", and free of the usual networking clichés.

### First message and follow-ups
- The opening message stays well under a hundred words: why they might care, plus one question about how they work or what's hard for them; leave out links, the pitch and any call request.
- Follow-up one after 24 hours with no reply brings a new angle; follow-up two after another 24 hours gives the insight in two lines and closes the loop. Each is shorter than the last, never "just checking in", never invents a resource, and leads with any new signal. Two at most.

### Reply handler and call booker
- Files each reply as keen, asking, later, wrong fit, wrong contact or firm no. Keen replies pass to the booker; questions get a straight answer and one question in return; later gets a date to come back; wrong fit or wrong contact prompts a polite ask for the right owner; a firm no gets a thank-you and a no-contact flag.
- The booker shares a single booking link, and only with the top two tiers; lower-tier leads go back to the team with an explanation. It never asks open-endedly about availability, never shares the link a second time, and records each booking in the CRM with the detail and reply that produced it.

### Reporter
- Each Monday: comments per post, new leads by tier, notes sent and accepted, messages and replies by category, calls booked and where they came from.
- Places every figure within the spread of your own previous weeks (thirds), or uses team targets until five weeks exist. Booked calls settle the verdict; comments only hint. Calls out the shape of the problem (busy comments yet few top-tier leads, invites accepted yet little reply, replies yet few calls) and proposes two changes at most.

## What you hand over
- Each weekday: up to 50 people at 80 or more with score, contact status, one true detail and a note waiting for a yes. `examples/one-lead.md` follows one person through every step.
- The parked list with reasons.
- Every Monday: the numbers in thirds of your own weeks, the shape of the problem, two changes at most.

## If something is missing
- The list comes up short: send fewer. The bar stays at 80.
- Free LinkedIn account: only a few personalised invites a month go through, so save notes for tier 1 and send the rest without one.
- No booking link or no rule for who gets it: the booker stops and asks.
- Under five weeks of history: rate against targets written down first (`--targets`).

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/invite-note.txt --type note                                  # under 200 characters, no link
python3 scripts/draft_gate.py check examples/first-message.txt --type linkedin --max-chars 600 --proof examples/proof.md
python3 scripts/slop_check.py examples/first-message.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Never
- Send a note, message, follow-up or booking link without a person's yes.
- Lower the fit bar to hit a number, or guess an email address.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/tiers-and-messages.md`: what tier 1, 2 and 3 mean, one example per message, and what each kind of reply gets.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one lead through every step, two drafts and results. All made up.
- `scripts/`: `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
