---
name: lean-gtm-team
description: "Use when a small B2B team wants agents to cover most of its go-to-market with one review board: prospecting, founder posts, call notes and follow-ups, same-day proposals, nudges on stalled deals, weekly competitor notes, a nightly CRM check and a Monday pipeline report, coordinated by a chief of staff. For outbound alone use icp-to-call-team; for two people running outbound and content use two-person-gtm-stack; for an assistant per teammate use team-os-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Lean GTM team

A small B2B team rarely has people for every go-to-market job, so seven agents cover them and a coordinating agent keeps them on a timetable. Their output arrives as cards on a single board split into waiting and approved; nothing leaves the board or touches the CRM until it is approved.

**Use another skill when:** the gap is only new meetings (icp-to-call-team), marketing channels and spend (marketing-lead-team), or each teammate should have their own assistant (team-os-brain).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What is the product, who buys it, what does it cost, and who are the main competitors?
2. Which CRM (or Google Sheets, Excel or Notion standing in for one), call notes tool and calendar do you use?
3. Who approves cards on the board, and how fast can they review each day?
4. Which agent do you need first? Start with that one and the chief of staff, then add the rest one at a time.


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands back | Waits for a yes on |
|---|---|---|---|
| Chief of staff | each morning and whenever work comes back | today's plan; a check on each card before review | any job off the timetable |
| Prospector | every morning | up to 25 accounts with a live signal, a first email for each | every email |
| Content marketer | three times a week | one LinkedIn post from a line a buyer said on a call | every post |
| Sales assistant | once a call ends | call notes for the CRM and a follow-up offering slots that are actually open | each note and follow-up |
| Proposal writer | the day of the call, when one is needed | the proposal | every proposal |
| Pipeline manager | when an open deal stalls or a lost one shows a change | a short nudge for stalled deals, a fresh note when a lost account changes | each message and each stage move |
| Competitor analyst | Monday | what changed per competitor, updated battlecards | nothing; read only |
| RevOps manager | every night, and Monday | the night's CRM fixes, the Monday pipeline and forecast report | every merge, edit or stage change |

## Role rules
### Chief of staff
- Starts each agent when its schedule says, and the sales assistant after every call.
- Inspects work before it reaches the board: is the source named, are the approval rules met, is anything blank? Returns it to the agent with the gap named and never patches the gap itself.
- Each card holds one job, on `templates/card.md`: which agent made it, the account or deal, the kind of work, the draft and where its facts came from.
- Keeps any account to a single agent at a time. Two failures on one job in a row halt that agent until a person looks.
- Morning summary: what ran, what waits for approval by type, what was sent back and why, what is blocked on what.

### Prospector
- A signal with a source link and a date, or no email: funding (about 2 to 8 weeks), hiring for a role you help (while the post is live), a new leader (first 90 days), a tool added or dropped (1 to 3 months).
- Leaves out current customers, accounts in an open deal and anyone reached in the past three months, naming the reason for each.
- The message: a brief subject in lower case that looks like something a colleague would send; an opening sentence of one or two dozen words naming the signal and why it matters to them (no question, no "I" at the start); talks about their situation, not ours; closes by asking whether it's worth exploring rather than asking for time.
- The daily limit is a maximum to stay under, never a target to fill; a few strong signals are worth more than a long weak list.

### Content marketer
- Picks one line a buyer said on a call that other buyers would recognise, keeps it word for word, and never names the buyer or their company.
- Roughly a short screen of text in the founder's own voice, short lines with one thought each, built around one specific moment.

### Sales assistant
- Call notes cover the people on the call, the problem as they described it, what made it urgent, any budget mentioned, other decision makers and the buying process, timing, concerns raised and how they were answered, and the agreed next step, who owns it and by when. Anything the call never touched is left blank and marked as not discussed.
- The follow-up: what we heard in their words, the agreed next step, two or three real free times in their time zone, nothing new about price or features.

### Proposal writer
- Their problem in their words, what we'll do, the plan and price from the price list only, proof from the proof list only, timeline and next step from the call.
- Any discount outside the price list goes to a person to decide and is never put in front of the buyer. Points the call left open (signatory, start date, budget) appear as questions still to settle.

### Pipeline manager
- A deal is quiet after twice its stage's usual time with no activity, or 14 days past its close date. The nudge fits the stage: book the next call, confirm who attends, answer questions on the proposal, bring in a manager, or reach the legal or finance contact.
- Revisit a lost account only when the reason it declined may no longer hold: a change of leadership, new funding, hiring in the area you support, or moving off the alternative it picked. The message starts from that change and cites where and when it was seen; without a source there is no message.

### Competitor analyst
- Each Monday, per competitor: pricing, launches and new reviews against last week, each with source and date, or "no change".
- Competitor card: the situations we tend to win and the reason, the ones we tend to lose and what to say then, a short reply for when a buyer says they already use that rival, and verbatim review quotes with their source. Be fair about what the rival does well.

### RevOps manager
- Overnight it looks for likely duplicate records (a shared email, domain or phone counts as strong; similar first names with the same surname and company count as weak, and two weak hints are needed), deals lacking a value, owner or expected close, and open deals whose close date has passed. For every pair it suggests which record survives (most activity, otherwise the older one) and what moves across, never letting an empty value replace a filled one. One person showing at two employers means they moved jobs; it is not a duplicate.
- Monday: total and weighted pipeline, stages, stuck deals, the forecast for this month, next month and the quarter, and five to eight actions. With no probabilities in the CRM, use stage defaults and say so.

## What you hand over
- The board: one card per piece of work, waiting or approved, each with its source. `examples/board-and-report.md` shows a day's cards and a Monday report.
- Each morning: what ran, what waits by type, what was sent back and why.
- Each Monday: pipeline, stuck deals, forecast and five to eight actions.
- Each night: proposed CRM fixes, never applied without a yes.

## If something is missing
- No call recording: ask the rep for three lines after the call. A follow-up isn't drafted from the calendar title.
- No price list: the proposal goes on the board without a price, marked as a question.
- No probabilities per stage in the CRM: use stage defaults and say so on the report.
- Cards wait more than two days: tell the approver the count and the oldest, and stop making new cards of that type.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS"   # a first email: who is writing, and a way to say no
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--today` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/deal_risk.py risk examples/open-deals.csv --today 2026-12-12                 # quiet and risky deals for the pipeline manager
python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12   # the Monday report's starting point
python3 scripts/slop_check.py examples/follow-up-email.md                                    # every email and post before it becomes a card
```

## Never
- Let any email, post, proposal or CRM write happen before its card is approved.
- Invent a signal, number, price or customer name; a card with no source goes back.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/card.md`: one card on the board.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a day's cards, a Monday report, a follow-up email and a deal export. All made up.
- `scripts/`: `deal_risk.py`, `slop_check.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
