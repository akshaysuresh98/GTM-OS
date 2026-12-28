---
name: lead-magnet-machine
description: "Use when a team wants inbound leads from LinkedIn giveaway posts: comment-a-keyword posts, choosing or building the giveaway, turning standout posts into reusable ideas, briefing the visual, sorting commenters into tiers, checking everything before a giveaway goes live, or drafting the comment replies, DMs and follow-ups after a post. For weekly posting without giveaways use linkedin-content-team or linkedin-post-team; for cold LinkedIn DMs use signal-dm-system."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.4.0"
  part-of: gtm-os
---

# Lead magnet machine

Posts that bring leads are built, not improvised: from what buyers already read, from a real insight or a timely topic with its evidence, and from a giveaway worth asking for. Commenters are tiered before anyone gets a message.

**Use another skill when:** most posts give nothing away and the goal is steady posting (linkedin-content-team) or posts judged by booked calls (linkedin-post-team), or you're writing to people who never commented (signal-dm-system).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who is the ICP, and who are the competitors?
2. Which accounts do your buyers follow?
3. What can you give away (templates, playbooks, data)?
4. Who approves posts and DMs?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Business model | once, then quarterly | scanner |
| Scanner | weekly | content analyst |
| Content analyst | weekly | writer |
| Writer and visual | per post | a person to approve |
| Commenter desk | after each post | a person to approve |

## Role rules
### Business model
- ICP, positioning, competitors, and why deals were won and lost, from the site and the CRM, one line each with its source, corrected by a person before anything else runs.

### Scanner
- Posts at three times their author's usual comment count or more, from the last month, on your topics, read by people like your buyers. Skips giveaways you couldn't match and stories that aren't yours to tell.

### Content analyst
- Each standout post becomes a building block on the card in `references/building-blocks.md`: the insight or timely topic, its evidence, and the shape that made it work. No evidence, no block.

### Writer and visual
- One building block per post; the giveaway is built first and passes the giveaway test; the visual shows its depth and carries the trigger word, which the post's text never asks for.

### Commenter desk
- Before the post: runs the check in `references/launch-day.md` with someone who didn't write it; one "no" and the post waits. Under the post: drafts replies from the same page, never the same line twice in a row, for a person to type.
- Tiers each commenter by role and company with the written rule; everyone who asked gets the resource; tier one and two also get one question. Two follow-ups at most, a day apart, stopped by any reply. The booking link goes only to people who fit and have shown interest. A prep note for each call.

## What you hand over
- Per post: the building block it came from, the finished giveaway, the post, the visual brief with its trigger word, and the DM for each tier. `examples/one-post.md` is a finished set.
- After the post: the commenter table with tier and reason, tier one first, and drafts waiting for a yes.
- A half-page prep note for each call booked from the post.

## If something is missing
- Nothing real to give away yet: build the giveaway first. Don't write the post around something that doesn't exist.
- A commenter's role or company isn't public: tier three, resource only. Don't guess them up a tier.
- The insight has no source: turn it into the author's own experience if that is true, or drop it.
- Messages to non-connections are closed: reply under the comment and invite them to connect; don't send the same reply to everyone.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.
People who commented asked for the resource, so they may have it. Anyone on the list still gets nothing.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--today` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 30 --min-accounts 1 --today 2026-12-21   # posts far above their author's usual
python3 scripts/draft_gate.py check examples/post.txt --type post --proof examples/proof.md
python3 scripts/draft_gate.py check examples/dm-tier1.txt --type reply --proof examples/proof.md
python3 scripts/slop_check.py examples/post.txt
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Reuse another author's personal numbers or story.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/building-blocks.md`: the building-block card, the giveaway test, the post shape, the visual brief, the tiers and the messages.
- `references/launch-day.md`: the check before the post goes up, and replies for each kind of comment.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: niche posts and one giveaway post from building block to call prep. All made up.
- `scripts/`: `content_numbers.py`, `draft_gate.py` (uses `slop_check.py`), `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
