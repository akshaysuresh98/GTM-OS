---
name: linkedin-inbox-team
description: "Seven agents that run a LinkedIn inbox so nobody waits a day: a reply watcher, a sorter that gives each reply one label, a researcher who rereads the thread and profile, an objection handler, a qualifier by tier, a booker that sends one link only to people who fit, and quiet-thread follow-ups, with every reply waiting for a person's yes. Use when LinkedIn replies pile up or when outbound and content bring more conversations than a person can answer."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn inbox team

Seven agents make sure every reply gets an answer, and that only people who fit get the calendar. They draft; a person approves every message before it goes.

## Start by asking
1. Who fits for a call: tiers 1, 2 and 3 for your ICP?
2. What may an answer say: confirmed prices, features, dates, customers?
3. Which DM tool and CRM (or sheet) do you use, and what is the booking link?
4. Who approves replies, and how often during the day?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Reply watcher | every 15 minutes in working hours | sorter |
| Sorter | per reply | researcher |
| Researcher | per reply | objection handler or qualifier |
| Objection handler | objections and questions | you |
| Qualifier | interested replies | booker |
| Booker | interested and fitting | you, then the CRM |
| Quiet-thread follow-ups | each morning | you |

## Role rules
### Reply watcher
- Collects every message that arrived after our last one, every response to a nudge however short, and requests from people we never contacted. Quotes them exactly and works from the longest-waiting first.
- When the inbox can't be reached, it posts that in the team channel, since a quiet channel would be read as nobody replying.

### Sorter
- One label per reply, read from the whole thread: interested, question, objection, not now, referral, not interested, unsubscribe, out of office.
- Pushback phrased as a question (asking the price while saying there's no budget) counts as pushback. A friendly agreement without a next step counts as interest, flagged as soft. An emoji reaction on its own gets treated as a question: ask for their view. Pointing us to a colleague is a referral, and the colleague's name is recorded. Asking us to stop sets a no-contact flag that every agent respects. Wanting a call never turns a question into interest.

### Researcher
- Rereads the whole thread and the person's profile and company before any answer, so the reply fits what they actually said.

### Objection handler
- Keep it short and in the language and register they used; lead with the actual answer rather than thanks or agreement; no sales pitch and no sympathetic-but-pushy stock phrases; say nothing on pricing, capabilities, timelines or clients beyond what the context file supports. Read it aloud and rewrite whatever sounds unnatural.
- If someone asks whether the messages are automated, the answer is honest: an assistant drafts and a person reads and sends every message. Say it only while that's true.

### Qualifier and booker
- Interested is not enough: tier 1 or 2 goes to the booker; tier 3 gets help and no link; unknown company or size goes back to the team.
- The booker offers a single booking link or a pair of specific slots rather than an open question about availability, in a couple of lines that match their tone and say what they gain from the call. It records the booking with its tier and the reply behind it, then leaves a brief note for the rep.

### Quiet-thread follow-ups
- Each morning, a fresh angle for threads gone quiet, shorter each time, never "just following up"; any reply stops them.

## Checks
```bash
python3 signal-engine/skills/signal-engine/scripts/slop_check.py replies/*.md
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check reply.txt --type reply --proof proof.md
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-weeks.csv --current this-week.csv
```

## Never
- Send a reply or a booking link without a person's yes.
- Tell someone a person wrote a message when that isn't true.
- Write again to anyone who asked to stop.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
