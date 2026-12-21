---
name: signal-outbound-team
description: "Seven agents for outbound that only writes when there is a buying signal: a signal finder, a competitor watcher that lists people engaging with competitors' posts, a qualifier with an 8-question fit score and tiers, a researcher who needs one true detail per lead, a first message that asks one question about their process, a follow-up 24 hours later and a reply handler. Use when setting up signal-led LinkedIn or email outbound where no signal means no message."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Signal outbound team

Seven agents split the prospecting day between them, and they share one rule: without a buying signal, nobody writes. A job title is only your reason to reach out; a signal is their reason to respond. A person approves every message.

## Start by asking
1. The ICP card: who (size, stage, country, industry), the stack that shows the problem, the moment that opens the window, the buyer and what they're judged on, and who you turn down.
2. Which competitors and niche creators show up in your deals?
3. Which signals matter for you (drop the ones that don't connect to your pain)?
4. Which DM tool and CRM, and who approves messages?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Signal finder | weekdays at 07:00 | qualifier (strong and medium signals) |
| Competitor watcher | weekdays, with the signal finder | qualifier |
| Qualifier | when leads arrive | researcher (80 and up) |
| Researcher | when the qualifier passes leads | first message |
| First message | per brief | you, then follow-up or reply handler |
| Follow-up | 24 hours after the first message, no reply only | you |
| Reply handler | on any reply | you |

## Role rules
### Signals and their windows
| Signal | What it tells you | How long it stays useful | Person to reach |
|---|---|---|---|
| Raised money | fresh budget and growth targets | roughly two months from the announcement | whoever runs the team expected to grow |
| Job ad for a role you support | they are putting money into the problem | as long as the ad stays up | the person hiring |
| New head of the function | a fresh mandate to change things | their first three months | that new head |
| Comment on your own post | the topic is on their mind | within days | the person who commented |
| Activity on a competitor's post | they are shopping the category | within days | the person who engaged |
| A comment left on a post about your problem area | the issue is live for them | only a few days | whoever left it |

- Every signal carries its source link and the date it happened. Two signals on one account travel together. Weak signals stay with the finder.

### Competitor watcher
- Records who reacts to competitors' posts and to niche creators' posts on your problem: the post link, the date, and their comment quoted exactly (a comment weighs more than a like). Watches only the competitors that actually show up in your deals. It never comments and never contacts anyone.

### Qualifier
- If the ICP card is too vague to pull a list from by tomorrow, or empty, it asks the team to fix it before scoring anyone.
- Removes customers, open deals, people already contacted or marked do-not-contact, and duplicates sent by two agents; then scores eight yes-or-no questions out of 100, fixed for a month, and gives the tier.
- 80 and up go to the researcher, best first; the rest are parked with the reason and rescored when a new signal appears. Ten to fifteen checked by hand on day one; more than 20% off means fix the ICP card. Never lowers the bar.

### Researcher, first message, follow-up, reply handler
- One true, linked detail per lead; no detail, no message.
- The first message starts from the signal, stays under about 75 words, and ends with a single question on how they handle the work today. No pitch.
- A single follow-up a day later, with a fresh angle, goes only to people who haven't answered; any reply cancels it.
- Replies get one to three sentences in their tone, one question at most, nothing the team hasn't confirmed; a request to stop ends all contact.

## Checks
```bash
python3 signal-engine/skills/signal-engine/scripts/draft_gate.py check dm.txt --type linkedin --proof proof.md
python3 signal-engine/skills/signal-engine/scripts/slop_check.py drafts/*.md
python3 growth-plays/skills/growth-plays/scripts/own_history.py rate --history past-weeks.csv --current this-week.csv
python3 agent-teams/skills/agent-teams/scripts/schedule_check.py lint --jobs jobs.csv
```

## Never
- Send a message, connect, comment or like on anyone's behalf without a person's yes.
- Treat a signal with no link and date as a signal.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
