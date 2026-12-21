---
name: lean-gtm-team
description: "Seven working agents plus a coordinating chief of staff for a small B2B team (prospecting, founder content, call follow-up, proposals, pipeline nudges, competitor notes, CRM upkeep). Each piece of work becomes a card on a single review board, and only cards a person marks approved reach a buyer or the CRM. Use when a small B2B team wants a full GTM team of agents on a schedule, a nightly CRM check, a Monday pipeline report or same-day proposals."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Lean GTM team

A small B2B team rarely has people for every go-to-market job, so seven agents cover them and a coordinating agent keeps them on a timetable. Their output arrives as cards on a single board split into waiting and approved; nothing leaves the board or touches the CRM until it is approved.

## Start by asking
1. What is the product, who buys it, what does it cost, and who are the main competitors?
2. Which CRM (or Google Sheets, Excel or Notion standing in for one), call notes tool and calendar do you use?
3. Who approves cards on the board, and how fast can they review each day?
4. Which agent do you need first? Start with that one and the chief of staff, then add the rest one at a time.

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
- Each card holds one job: which agent made it, the account or deal, the kind of work, the draft and where its facts came from.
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

## Checks
```bash
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py risk deals.csv                 # quiet and risky deals for the pipeline manager
python3 deal-desk/skills/deal-desk/scripts/deal_risk.py brief deals.csv --target 250000 # the Monday report's starting point
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md                     # every email and post before it becomes a card
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv        # the team's schedule and approvers
```

## Never
- Let any email, post, proposal or CRM write happen before its card is approved.
- Invent a signal, number, price or customer name; a card with no source goes back.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
