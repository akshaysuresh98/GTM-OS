---
name: full-funnel-sales-team
description: "Use when a sales team wants a complete set of agents across email and LinkedIn, from first signal to booked call: ICP, signals, lookalikes, buying group, verified contact data, research, email and LinkedIn writers, replies, follow-ups, meeting prep and CRM upkeep with duplicate merging. For a leaner nine-step version use icp-to-call-team; for a small team that also needs proposals and pipeline nudges use lean-gtm-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Full funnel sales team

A dozen agents grouped in four stages: choose accounts, choose contacts, draft outreach, manage the pipeline. All of them draw on a single sales memory and hand work over in one team channel; a teammate approves anything before it leaves.

**Use another skill when:** you want fewer roles and no contact-data step (icp-to-call-team), the gaps are proposals, stalled deals and reporting (lean-gtm-team), or two people do all of it (two-person-gtm-stack).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What do you sell, who is your best customer in one sentence, and what proof may you use?
2. Which CRM (or sheet), lead database, enrichment providers, sequencer (drafts only) and booking tool do you use?
3. Who approves emails, LinkedIn messages, replies and merges?
4. Which accounts or people must never be contacted?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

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
- A short invite note, under 200 characters, giving one concrete reason to connect (something they posted, a common interest, the signal), with no pitch, link or request, and not a repeat of the email.
- After they accept, wait a day or two, then send a few lines that build on that reason with one helpful idea and check whether the topic interests them; don't ask for a call.

### Meeting prep
- Half an hour before a call, a single quick-read page for the rep: commitments already made at the top, then the person and their reason for meeting, their own words so far with dates, the current signal, earlier calls, expected pushback with replies, a few questions to ask, the single next step to aim for, and topics to avoid. Each fact cites where it came from.

### CRM keeper
- Checks every list before the writers: new, known but never contacted (link it), or stop (contacted in 90 days, open deal, customer, asked not to be contacted).
- Strong match: same email, domain or phone digits. Weak match needs two: a close first name, same last name, same company. Keep the record with most activity, then the oldest; take the newest non-empty value per field; keep every note. Every merge waits for a yes.

### The other roles
- ICP agent, signal finder, buying-group mapper, researcher, email writer, follow-ups and reply handler: their rules are in `references/other-roles.md`. In short: sourced signals with windows, one true linked detail per person, short first touches with one question and no meeting ask, follow-ups that add something new and stop after two, replies in the sender's tone with no unconfirmed promises.

## What you hand over
- Each day: leads at 80 or more, screened against the CRM, with a verified contact, one true detail and drafts waiting for a yes.
- Half an hour before each call: the one-page prep. `examples/meeting-prep.md` is a finished one.
- The merge list: pairs, which record survives and why, waiting for a yes.

## If something is missing
- No email found after every source: LinkedIn only, or leave the person out. Never build an address from a pattern.
- An accept-all address: hold it until the team says those are allowed.
- The CRM can't be read: ask for an export of customers, open deals and opt-outs, and hold all drafts until it's checked.
- Nothing is known for a part of the prep page: write "not known", so the rep asks.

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
python3 scripts/draft_gate.py check examples/first-email.txt --type first-email --proof examples/proof.md
python3 scripts/draft_gate.py check examples/invite-note.txt --type note
python3 scripts/slop_check.py examples/first-email.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Never
- Send, connect or merge without a person's yes.
- Guess an email, or name a customer as proof without their agreement.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/other-roles.md`: the rules for the ICP agent, signal finder, buying-group mapper, researcher, email writer, follow-ups and reply handler, with the signal windows and the fit score.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a meeting prep page, an email, an invite note and results. All made up.
- `scripts/`: `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
