---
name: icp-to-call-team
description: "Use when setting up a team of agents that takes one ICP all the way to booked calls by email or LinkedIn: writing the ICP from best customers, dated signals, a CRM check, research with a fit score, mapping the buying group, first touch, follow-ups, replies and a weekly read, with a lead agent checking each hand-off. For twelve roles with contact data, meeting prep and CRM upkeep use full-funnel-sales-team; for LinkedIn only use linkedin-lead-gen-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# ICP to call team

A lead agent and nine agents take one ICP all the way to booked calls. They all read one shared brain, each owns one step, and the lead checks every hand-off. Every message waits for a person's yes.

**Use another skill when:** you also want verified contact data, lookalikes, meeting prep and CRM upkeep (full-funnel-sales-team), LinkedIn only (linkedin-lead-gen-team), or a team to run proposals and pipeline too (lean-gtm-team).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What does the product do, for whom, at what price, and who are your three to five best customers and why?
2. Which CRM (or sheet), enrichment and sequencing tools do you use? The sequencer makes drafts only.
3. Who approves messages, and in which channel do the agents hand work to each other?
4. Which countries, sizes or industries are off limits?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Step | Role | Hands to |
|---|---|---|
| 0 | GTM lead | assigns each step, checks hand-offs, posts the daily summary |
| 1 | ICP agent | signal finder |
| 2 | Signal finder | CRM checker |
| 3 | CRM checker | researcher |
| 4 | Researcher | buying-group mapper, for accounts scored 80 or more |
| 5 | Buying-group mapper | opening-message writer |
| 6 | Opening-message writer | a person to approve, then follow-ups |
| 7 | Follow-ups | reply handler, as soon as anyone answers |
| 8 | Reply handler | you |
| 9 | Analyst | GTM lead, every Friday |

## Role rules
### GTM lead
- Never accepts a signal, number or customer name without a source; sends it back.
- Allows only one agent per account at any stage. A stage that fails twice on one account halts and goes to a person.
- Short messages: what changed, and what waits on whom.

### ICP agent
- Writes the ICP from what the best customers share: who they are, the tools that show the problem, what happened before they bought, and the buyer and the number they're judged on.
- Test: could someone pull a list of roughly 500 to 5,000 contacts from these filters? Too many, tighten; too few, loosen. Unsourced proof reads "none yet". A person approves the ICP before it's used.

### Signal finder
- Each signal has a link, a date, an outreach window and who to contact, from the table in `references/signals-and-score.md`. Two signals on one account travel together: that is the strongest case.

### CRM checker
- Compares on email (ignoring case), cleaned company domain, and person-plus-company name. Unknown people proceed; people already in the CRM who were never reached proceed and are linked; anyone reached in the past three months, in an open deal, already a customer or opted out is held back. Combining records needs a yes: the busiest record survives, otherwise the older; blanks never replace values; all notes are kept.

### Researcher
- For each person, one recent and verifiable detail with its link that connects to your problem area, plus a fit score out of 100 on the card in `references/signals-and-score.md`. Without such a detail nothing is written; a score below 80 is set aside with the reason.

### Buying-group mapper
- Identifies who controls the budget, who lives with the problem every day and who would use the product, recording for each their title, tenure, manager, the metric they answer for, the problem they face and how best to reach them, all from public sources with citations. A role with no clear person is left blank, and no email is invented.

### Opening-message writer, follow-ups, reply handler
- First touch opens on the signal, stays short, asks one question, no link, no meeting ask.
- Follow-ups bring something new each time, get shorter, stop on any reply, and stop after two.
- Answers to replies stay short and match how the person wrote, ask no more than one question, and leave out any price, capability or date the team hasn't signed off.

### Analyst
- Places each campaign's results within your own history (upper, middle or lower third), falling back to team targets until there are five past campaigns. The verdict rests on replies and positive replies; opens only hint. Ends with the pattern seen and no more than two changes to try.

## What you hand over
- The ICP card, approved, with how many contacts its filters return.
- Each day: accounts at 80 or more with signal, score, buying group and a draft waiting for a yes. `examples/one-account.md` is a finished one.
- The lead agent's summary: what moved, what was sent back and why, what waits on whom.
- Every Friday: the week in thirds of your own history, and at most two changes.

## If something is missing
- Fewer than three real customers: write the ICP as a guess, mark it so, and review it after the first ten replies.
- The CRM can't be read: ask for an export of customers, open deals and opt-outs. Hold all drafts until it's checked.
- Nobody public fits a buying-group role: leave it blank and make it a question for the first call.
- A step fails twice on one account: stop there and hand it to a person with what was tried.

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
python3 scripts/slop_check.py examples/first-email.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Never
- Send, connect, comment or write to the CRM without a person's yes.
- Guess an email address or fill an empty role with a made-up person.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/signals-and-score.md`: the signal windows, the fit score out of 100, and the buying-group card.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one account from ICP to draft, and results. All made up.
- `scripts/`: `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
