---
name: linkedin-sales-team
description: "Use when a founder or small sales team wants agents that share one LinkedIn lead table with clear ownership: a prospector, a researcher who scores out of 100, an opener that asks about the buyer's work, up to two follow-ups with a new angle each, and a replier that checks fit before offering a call. For one person sending DMs from signals use signal-dm-system; for enrichment, giveaway posts and a weekly report too use linkedin-lead-gen-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# LinkedIn sales team

Most LinkedIn outreach fails before anyone reads it: it goes to people with no reason to talk this week, it opens with the product, nobody writes a second time, and replies sit for days. Five agents each take one of those failures. They share a single lead table, where each lead carries one status and only the agent that owns that status may touch it. Every message is a draft until a person approves it.

**Use another skill when:** one person writes and sends (signal-dm-system), you need contact data, giveaway posts and a report (linkedin-lead-gen-team), or replies are already piling up (linkedin-inbox-team).

## Start by asking
**Ask first, then stop.** Send all 5 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which companies and which job titles buy, and who do you turn away?
2. Which part of the buyer's daily work does your product change? The first message asks about that.
3. Which events give someone a reason to talk now (a raise, a hire in an area you help, a comment on your topic or on your post)?
4. What may an answer say on price, setup time, what the product does and doesn't do, and which customers can be named?
5. Whose LinkedIn and voice is it, which CRM or sheet holds the table, how are approved messages sent (a DM tool, or by hand), where does the team approve drafts, and what is the booking link?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Owns the status | Hands to |
|---|---|---|---|
| Prospector | weekday mornings | (adds rows as found) | researcher |
| Researcher | when a new lead arrives | found | opener, if the score is 70 or more |
| Opener | when a research note arrives | researched | a person to approve |
| Follow-ups | weekday mornings, after the prospector | sent | a person to approve; the replier once someone answers |
| Replier | whenever a reply comes in | replied | a person to approve, then the calendar |

A person owns "waiting for approval" and "booked". Nobody owns "parked" (it waits for a new signal) or "do not contact" (it never changes).

## Role rules
### Prospector
- A good fit without a reason to talk this week is just a name. Each row needs both: the company and title match the context file, and a dated event with a link (a raise, a job ad for the area you help, a comment under your post or another author's post in your field).
- For a raise, pick whoever runs the team expected to expand; for a job ad, the hiring manager rather than the recruiter; for a comment, the commenter. Two events for one person go on the same row.
- Leaves out customers, open deals, anyone on the never-contact list and anyone already in the table. When someone commented, keep their exact words for the opener.
- Stops when the next candidate is a stretch; a short list of strong leads beats a long list of names. It never messages, likes or comments.

### Researcher
- Reads the CRM history first (an earlier "not now" changes the approach), then the person's profile, their recent posts and comments, the company site and job ads, and the event itself. A job ad often shows how the work is done today.
- Scores fit out of 100: company match 40 (full match 40, one miss 25, two misses 10), owns the problem 25 (owns it 25, reports to the owner 15), timing 25 (event less than a month old 25, otherwise 10), something concrete to ask about 10. These weights are a starting point for your market.
- 70 or more moves to the opener; below that, the row is parked with the reason.
- The note gives the score broken down, what the person is responsible for, the event and why it matters to them now, their apparent current way of working, their own words with a link, our history, the question to ask, and what not to bring up. Every fact has a link or says "not found"; quotes stay exactly as written; nothing about family, health or private life.

### Opener
- Open with a single line naming the specific thing we noticed (no flattery), followed by one question on their current approach to that part of the job, simple enough to answer in a few seconds.
- No product, no link, no call request. The message should only make sense to this one person, and every fact must come from the research note.
- If a connection request has to go first, send it without a note or with the first line alone, and ask the question once they accept.
- With no event in the research note, nothing gets written; the row goes back to the researcher.

### Follow-ups
- Silence isn't a no; the same message sent twice is. The first follow-up waits about three days, the second about five more; after that the row is parked until a new event appears.
- Each follow-up is shorter than the one before and uses an angle not yet tried with this person, taken in this order: something new on their side, another step of the same work, how the problem looks to their manager or their team, or a genuinely useful resource that exists. The angles used are recorded on the row.
- No "just checking in" or similar filler, and at most one question.
- A reply ends follow-ups immediately; the row moves to the replier.

### Replier
- Answer what they actually said before asking for anything. Sort the reply: keen, answered our question, asked something, pushed back, later, or no.
- Check fit from the thread and the research note before asking: does the company match, do they own the problem, did they describe it themselves, is there something pushing them to move soon? If one answer is missing, ask a single question to get it.
- Offer a call only when they are both interested and a fit: one line on what the call will cover, tied to their words, plus the booking link. Someone keen who doesn't fit gets an honest "later, when ..." and something useful instead of a link. Never send the link while a question of theirs is still unanswered.
- A "later" gets a date to come back and that date is kept. A "no" gets thanks and the row becomes "do not contact", which every agent checks first.
- One to three sentences, their language and tone, one question at most, nothing on price, features, dates or customers beyond the context file; when unsure, promise to confirm and check with the team. If asked whether messages are automated, say truthfully that an assistant drafts and a person approves and sends.
- Once booked, a short note for the call: why they agreed in their words, what was already said, and three questions to ask.

## What you hand over
- The lead table, each row with one status, one owner and its next step.
- For each lead at 70 or more: the research note with a link on every fact, and an opener waiting for a yes. `examples/research-note.md` is a finished one.
- Each morning: who is due a follow-up, with the angle to use next.
- For each booked call: why they agreed, what was said and three questions to ask.

## If something is missing
- A lead has no event link or date: it stays at "found" and goes back to the prospector.
- The note can't show who owns the problem: score those points 0 and say what would settle it.
- A reply asks something the context file doesn't cover: promise to check, and ask the team the same day.
- Nobody approves drafts for a day: tell them how many people are waiting and how long. Send nothing.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--today` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/lead_tracker.py check --tracker examples/lead-tracker.csv --never examples/never-contact.csv --today 2026-12-21   # exit 1: the sample table has six problems to find
python3 scripts/draft_gate.py check examples/opener.txt --type linkedin --proof examples/proof.md           # every opener, follow-up and reply before review
python3 scripts/slop_check.py examples/opener.txt                                                    # stock phrases and machine-writing tells
```

## Test before scheduling
- Run ten leads by hand, one agent at a time: would you write to these people yourself, does every fact in the note have a link, would you answer the first message? Correct each agent in plain words and keep the correction in its instructions.
- Turn the schedule on once a person would send at least eight of the ten first messages unchanged, and make sure someone approves drafts every day so replies don't wait.
- After about fifty leads, compare which events and which questions got answers; keep those and drop the rest.

## Never
- Send, connect, like or comment without a person's yes on that exact message.
- Write to anyone on the never-contact list, or to a lead another agent owns.
- Use a claim, figure or customer name the context file doesn't support.
- Keep messaging someone who replied, said no, or was parked without a new event.
- Run high volumes: LinkedIn limits invitations and messages and its terms restrict automation, so keep numbers low and send by hand when the tool is in doubt.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/lead-tracker.csv`: the columns of the shared table.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a research note with its opener, a lead table with mistakes in it and a never-contact list. All made up.
- `scripts/`: `lead_tracker.py`, `draft_gate.py` (uses `slop_check.py`), `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
