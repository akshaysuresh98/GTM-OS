---
name: linkedin-inbox-team
description: "Use when LinkedIn replies pile up or wait too long: sorting each reply into one label, rereading the thread and profile, answering objections and questions, qualifying by tier, offering one booking link only to people who fit, and reviving quiet threads. For replies one at a time inside the LinkedIn SDR set use linkedin-sdr-reply-handler; to fill the inbox in the first place use linkedin-lead-gen-team or signal-dm-system."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# LinkedIn inbox team

Seven agents make sure every reply gets an answer, and that only people who fit get the calendar. They draft; a person approves every message before it goes.

**Use another skill when:** you have a handful of replies to answer now (linkedin-sdr-reply-handler) or nothing coming in yet (linkedin-lead-gen-team, signal-dm-system).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who fits for a call: tiers 1, 2 and 3 for your ICP?
2. What may an answer say: confirmed prices, features, dates, customers?
3. Which DM tool and CRM (or sheet) do you use, and what is the booking link?
4. Who approves replies, and how often during the day?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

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
- One label per reply, read from the whole thread: interested, question, objection, not now, referral, not interested, unsubscribe, out of office. `references/labels-and-answers.md` has the tell, the next step and an example for each.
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

## What you hand over
- Every reply with its label, how long it has waited, and a draft for a yes, longest wait first. `examples/one-morning.md` is a finished one.
- For each booking: tier, the reply behind it, and a short note for the rep.
- A line in the channel when the inbox couldn't be read, so silence never looks like "no replies".

## If something is missing
- You can't see the whole thread: ask for it. Never answer from the last message alone.
- Company or role unknown: no booking link. Ask one question, or hand it to the team.
- The answer isn't in the context file: "let me check and come back to you today", and a note to whoever knows.
- Two labels fit: pick the more careful one (objection over question, not now over interested).

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.
An opt-out in a reply goes on that list the same day, with the reason and the date, before anything else is drafted.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/draft_gate.py check examples/reply-objection.txt --type reply --proof examples/proof.md
python3 scripts/slop_check.py examples/reply-objection.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Never
- Send a reply or a booking link without a person's yes.
- Tell someone a person wrote a message when that isn't true.
- Write again to anyone who asked to stop.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/labels-and-answers.md`: the eight labels, what to do with each, and an example answer.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one morning's inbox, a reply and results. All made up.
- `scripts/`: `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
