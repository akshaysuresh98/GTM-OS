---
name: signal-outbound-team
description: "Use when setting up a team of agents for outbound by LinkedIn or email where nobody is written to without a buying signal: a signal finder, a watcher of competitors' posts, a qualifier with eight fit questions and tiers, a researcher, a first message, one follow-up a day later and a reply handler. For DMs by one person use signal-dm-system; for LinkedIn from ICP to weekly report use linkedin-lead-gen-team; for a daily engine with a scored draft gate use signal-engine."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Signal outbound team

Seven agents split the prospecting day between them, and they share one rule: without a buying signal, nobody writes. A job title is only your reason to reach out; a signal is their reason to respond. A person approves every message.

**Use another skill when:** one person sends the DMs (signal-dm-system), LinkedIn is the only channel and you want lists, enrichment and booking too (linkedin-lead-gen-team), or you want calls booked from one ICP end to end (icp-to-call-team).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. The ICP card: who (size, stage, country, industry), the stack that shows the problem, the moment that opens the window, the buyer and what they're judged on, and who you turn down.
2. Which competitors and niche creators show up in your deals?
3. Which signals matter for you (drop the ones that don't connect to your pain)?
4. Which DM tool and CRM, and who approves messages?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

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
- Removes customers, open deals, people already contacted or marked do-not-contact, and duplicates sent by two agents; then scores the eight yes-or-no questions in `references/fit-score.md` out of 100, fixed for a month, and gives the tier.
- 80 and up go to the researcher, best first; the rest are parked with the reason and rescored when a new signal appears. Ten to fifteen checked by hand on day one; more than 20% off means fix the ICP card. Never lowers the bar.

### Researcher, first message, follow-up, reply handler
- One true, linked detail per lead; no detail, no message.
- The first message starts from the signal, stays under about 75 words, and ends with a single question on how they handle the work today. No pitch.
- A single follow-up a day later, with a fresh angle, goes only to people who haven't answered; any reply cancels it.
- Replies get one to three sentences in their tone, one question at most, nothing the team hasn't confirmed; a request to stop ends all contact.

## What you hand over
- Each weekday: the leads at 80 or more, best first, each with its signal, score, one true detail and a draft waiting for a yes. `examples/one-lead.md` is a finished one.
- The parked list, each with the reason, so it can be scored again when something new happens.
- Weekly: reply and positive-reply rate against your own past weeks, and one change to try.

## If something is missing
- The ICP card is empty or vague: stop and get it fixed. Nobody is scored against a guess.
- A signal has no link or date: it stays with the finder.
- No true detail about the person: park the lead. Don't send a general message instead.
- The CRM can't be checked: hold every message until someone confirms who is a customer or in an open deal.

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
python3 scripts/draft_gate.py check examples/first-message.txt --type linkedin --max-chars 600 --proof examples/proof.md   # up to about 75 words
python3 scripts/slop_check.py examples/first-message.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Never
- Send a message, connect, comment or like on anyone's behalf without a person's yes.
- Treat a signal with no link and date as a signal.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/fit-score.md`: the eight questions with their points, the tiers and how to check the score.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one lead from signal to reply, a first message, and results. All made up.
- `scripts/`: `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
