---
name: full-funnel-sales-team
description: "Twelve agents from first signal to booked call in four steps (find the accounts, find the people, write the outreach, run the pipeline): ICP, signals, lookalikes of best customers, buying group, verified contacts, research, email and LinkedIn writers, reply handling, follow-ups, meeting prep and a CRM keeper, all reading one sales brain and waiting for a person's yes. Use when a sales team wants a complete agent setup across email and LinkedIn with meeting prep and CRM hygiene."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Full funnel sales team

A dozen agents grouped in four stages: choose accounts, choose contacts, draft outreach, manage the pipeline. All of them draw on a single sales memory and hand work over in one team channel; a teammate approves anything before it leaves.

## Start by asking
1. What do you sell, who is your best customer in one sentence, and what proof may you use?
2. Which CRM (or sheet), lead database, enrichment providers, sequencer (drafts only) and booking tool do you use?
3. Who approves emails, LinkedIn messages, replies and merges?
4. Which accounts or people must never be contacted?

## The team
| Step | Role | Hands to |
|---|---|---|
| Accounts | ICP agent | signal finder, lookalike finder |
| Accounts | Signal finder | buying-group mapper |
| Accounts | Lookalike finder | buying-group mapper |
| People | Buying-group mapper | contact finder |
| People | Contact finder | researcher |
| People | Researcher | email and LinkedIn writers, for leads scored 80 or more |
| Outreach | Email writer | you, then follow-ups |
| Outreach | LinkedIn writer | you, then reply handler |
| Outreach | Reply handler | you |
| Pipeline | Follow-ups | you, then reply handler on any reply |
| Pipeline | Meeting prep | the rep, 30 minutes before each call |
| Pipeline | CRM keeper | screens each list before drafting starts, records each contact made, gets a yes before combining records |

## Role rules
### Lookalike finder
- Begins with a handful of your strongest customers and notes for each its headcount, funding stage, country, sector, tools, the event that came just before it bought, and its stated reason for buying where the CRM records one.
- Holds on to the few traits those customers have in common that connect to your problem area, and discards anything every company in the market shares. Gives each lookalike a 1 to 5 score on those traits, using a current signal to separate equal scores. Each lookalike carries its domain and the customer it resembles (that customer is named to prospects only with its permission).

### Contact finder
- Tries contact sources one after another, checks each email, and labels it confirmed, accept-all domain or missing. Accept-all addresses are used only once the team agrees. Personal mobiles stay linked to the individual rather than the main office number. Addresses are never guessed from a naming pattern.

### LinkedIn writer
- A short invite note giving one concrete reason to connect (something they posted, a common interest, the signal), with no pitch, link or request, and not a repeat of the email.
- After they accept, wait a day or two, then send a few lines that build on that reason with one helpful idea and check whether the topic interests them; don't ask for a call.

### Meeting prep
- Half an hour before a call, a single quick-read page for the rep: commitments already made at the top, then the person and their reason for meeting, their own words so far with dates, the current signal, earlier calls, expected pushback with replies, a few questions to ask, the single next step to aim for, and topics to avoid. Each fact cites where it came from.

### CRM keeper
- Checks every list before the writers: new, known but never contacted (link it), or stop (contacted in 90 days, open deal, customer, asked not to be contacted).
- Strong match: same email, domain or phone digits. Weak match needs two: a close first name, same last name, same company. Keep the record with most activity, then the oldest; take the newest non-empty value per field; keep every note. Every merge waits for a yes.

### The other roles
- ICP agent, signal finder, buying-group mapper, researcher, email writer, follow-ups and reply handler follow the same rules as the ICP to call team: sourced signals with windows, one true linked detail per person, short first touches with one question and no meeting ask, follow-ups that add something new and stop after two, replies in the sender's tone with no unconfirmed promises.

## Checks
```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-campaigns.csv --current this-week.csv
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Never
- Send, connect or merge without a person's yes.
- Guess an email, or name a customer as proof without their agreement.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
