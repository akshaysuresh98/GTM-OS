---
name: linkedin-lead-gen-team
description: "A dozen single-purpose agents that turn LinkedIn activity into booked calls, built on one principle: no lead hears from us until there's a genuine reason for them to answer. The jobs run from ICP and signals through a scored list, checked contact data, research, invite notes, first messages, nudges, reply triage, tiered call booking and giveaway posts, to a weekly report compared with your own past results. Use when building a LinkedIn-first lead generation system."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn lead gen team

Cramming lead generation into a single assistant tends to flatten every message to the middle. This setup gives a dozen agents one job each under a single principle: no lead hears from us until there's a genuine reason for them to answer. A person approves each note, message and booking.

## Start by asking
1. What does the product do, for whom, at what price, and who are the three to five best customers?
2. Which lead database, enrichment sources and DM tool do you use, and where is the CRM (or sheet)?
3. Who fits for a call: what counts as tier 1, 2 and 3?
4. Who approves messages, and in which channel?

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
- A brief invite built around the researched detail, with no pitch, link or request, not opening with "I", and free of the usual networking clichés.

### First message and follow-ups
- The opening message stays well under a hundred words: why they might care, plus one question about how they work or what's hard for them; leave out links, the pitch and any call request.
- Follow-up one after 24 hours with no reply brings a new angle; follow-up two after another 24 hours gives the insight in two lines and closes the loop. Each is shorter than the last, never "just checking in", never invents a resource, and leads with any new signal. Two at most.

### Reply handler and call booker
- Files each reply as keen, asking, later, wrong fit, wrong contact or firm no. Keen replies pass to the booker; questions get a straight answer and one question in return; later gets a date to come back; wrong fit or wrong contact prompts a polite ask for the right owner; a firm no gets a thank-you and a no-contact flag.
- The booker shares a single booking link, and only with the top two tiers; lower-tier leads go back to the team with an explanation. It never asks open-endedly about availability, never shares the link a second time, and records each booking in the CRM with the detail and reply that produced it.

### Reporter
- Each Monday: comments per post, new leads by tier, notes sent and accepted, messages and replies by category, calls booked and where they came from.
- Places every figure within the spread of your own previous weeks (thirds), or uses team targets until five weeks exist. Booked calls settle the verdict; comments only hint. Calls out the shape of the problem (busy comments yet few top-tier leads, invites accepted yet little reply, replies yet few calls) and proposes two changes at most.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-weeks.csv --current this-week.csv
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check note.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Never
- Send a note, message, follow-up or booking link without a person's yes.
- Lower the fit bar to hit a number, or guess an email address.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
