---
name: icp-to-call-team
description: "A GTM lead agent and nine agents that take one ICP from definition to booked calls: ICP, signals, CRM check, research with a fit score, buying-group mapping, first touch, follow-ups, reply handling and a weekly analyst, with every message waiting for a person's yes. Use when setting up an end-to-end outbound team of agents around one shared GTM brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# ICP to call team

A lead agent and nine agents take one ICP all the way to booked calls. They all read one shared brain, each owns one step, and the lead checks every hand-off. Every message waits for a person's yes.

## Start by asking
1. What does the product do, for whom, at what price, and who are your three to five best customers and why?
2. Which CRM (or sheet), enrichment and sequencing tools do you use? The sequencer makes drafts only.
3. Who approves messages, and in which channel do the agents hand work to each other?
4. Which countries, sizes or industries are off limits?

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
- Each signal has a link, a date, an outreach window and who to contact. Two signals on one account travel together: that is the strongest case.

### CRM checker
- Compares on email (ignoring case), cleaned company domain, and person-plus-company name. Unknown people proceed; people already in the CRM who were never reached proceed and are linked; anyone reached in the past three months, in an open deal, already a customer or opted out is held back. Combining records needs a yes: the busiest record survives, otherwise the older; blanks never replace values; all notes are kept.

### Researcher
- For each person, one recent and verifiable detail with its link that connects to your problem area, plus a fit score out of 100. Without such a detail nothing is written; a score below 80 is set aside with the reason.

### Buying-group mapper
- Identifies who controls the budget, who lives with the problem every day and who would use the product, recording for each their title, tenure, manager, the metric they answer for, the problem they face and how best to reach them, all from public sources with citations. A role with no clear person is left blank, and no email is invented.

### Opening-message writer, follow-ups, reply handler
- First touch opens on the signal, stays short, asks one question, no link, no meeting ask.
- Follow-ups bring something new each time, get shorter, stop on any reply, and stop after two.
- Answers to replies stay short and match how the person wrote, ask no more than one question, and leave out any price, capability or date the team hasn't signed off.

### Analyst
- Places each campaign's results within your own history (upper, middle or lower third), falling back to team targets until there are five past campaigns. The verdict rests on replies and positive replies; opens only hint. Ends with the pattern seen and no more than two changes to try.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-campaigns.csv --current this-week.csv   # the analyst
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check draft.txt --type first-email --proof proof.md              # blocks placeholders, unsourced figures, links
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Never
- Send, connect, comment or write to the CRM without a person's yes.
- Guess an email address or fill an empty role with a made-up person.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
