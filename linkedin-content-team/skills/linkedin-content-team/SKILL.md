---
name: linkedin-content-team
description: "Use when a founder or team wants to post on LinkedIn every week with help from agents: finding ideas from posts that beat their author's usual, writing and choosing opening lines, drafting in the author's voice with rotating formats, building an occasional giveaway, briefing the visual, and answering comments. For posts broken down line by line and ranked by booked calls use linkedin-post-team; for a giveaway-led lead system use lead-magnet-machine."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# LinkedIn content team

Posting every week is many small jobs: the idea, the opening, the format, the resource, the visual and the replies. Six agents each take one, hand work to the next in one chat, and a person approves every step that goes public.

**Use another skill when:** posts are judged by booked calls and you want a swipe file and tracker (linkedin-post-team), or every post gives something away and commenters become leads (lead-magnet-machine).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Whose account is it, and what do they want posts to produce (calls, leads, hires)?
2. Which accounts in the niche should we learn from?
3. A voice file: three to five of the author's best posts pasted in, words they use and never use. A brand file: colours, fonts, logo.
4. Who fits for a call (title, company, size)?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Step | Role | When | Hands to |
|---|---|---|---|
| 1 | Idea finder | Monday | you pick the week's ideas, then the opening writer |
| 2 | Opening writer | once an idea is picked | you pick one of three, then the post writer or giveaway builder |
| 3 | Post writer | posts without a resource | you, then the visual designer |
| 4 | Giveaway builder | posts that give something away | you, then the visual designer and inbox agent |
| 5 | Visual designer | after the text is signed off | a person to approve |
| 6 | Inbox agent | as soon as a post goes up | a person, then the idea finder with the questions readers raised |

## Role rules
### Idea finder
- Across your niche: this week's posts that drew several times the comments their author usually gets (measured against that author's recent median; adjust the multiple per niche). Leaves out giveaways you couldn't equal, personal stories that aren't yours to tell, and posts carried by the same circle of commenters.
- On your own profile: the previous week's posts ordered by calls booked, then DM replies, then comments, plus the exact questions readers left.
- Five ideas a week, each with a link, at least one from your own posts. If there isn't enough data to say why a post worked, it says so.

### Opening writer
- Ten openings from at least five angles (giving away your system, teaching the method, a real result, the reader's pain, a new tool's new job, a strong opinion, a moment), keeps three.
- Phone test: two lines, about 50 characters each, the first five words make sense alone. Cuts any opening that needs explaining, could start anyone's post, uses an unsourced number, asks a yes-or-no question, or isn't delivered by the post.

### Post writer
- Starts from the voice file and rotates formats so no two posts in a row share one (story, walkthrough, opinion, customer example, image-led).
- Write the point as a single plain sentence before drafting. Keep lines to one thought, prefer a list to a block of prose, include something specific (a named tool, a rule of thumb, a quote, a true figure), and end on a line other than a generic invitation to comment.
- Every fact is ours or credited, with its source under the draft.

### Giveaway builder
- Build the giveaway before the post: it solves one task, can be applied immediately, comes from your actual working method with anything confidential stripped out, and opens with a page explaining its contents and how to begin.
- Post shape: hook, a few lines on the manual way people do this now, the shift, each component on its own line, who keeps the final say if software is involved, what the giveaway contains, then the ending. The trigger word appears only on the image, never in the text; keep it brief, easy to spell and unique among your active posts.

### Visual designer
- Picks the visual that shows what the post says (a dashboard for a team of agents, a workflow for steps, folders for a pack, the real document, one chart for one number). Square, brand colours and fonts only, real names and files, readable on a phone, with a bottom band showing the author and the keyword for giveaways.
- Animates only after the static is approved, without restyling it; checks the first, middle and last frames of the exported file.

### Inbox agent
- Triages comments: a request for the giveaway (reply, then DM it, or invite them to connect if messaging is closed), a genuine question (answer under the post), pushback (one calm reply backed by a fact), compliments (like them), junk (ignore it and let the author know).
- DMs carry the resource and one question; one follow-up at most.
- When someone answers: reply to what they said, check them against who fits, and only then offer the booking link. People who don't fit get help and no link.

## What you hand over
- Monday: five ideas with links, one from the author's own posts.
- Per post: three openings to pick from, the draft with sources under it, and the visual brief, each waiting for a yes. `examples/one-post.md` is a finished one.
- After it's live: comments sorted, with drafts, and Friday's list of questions people asked.

## If something is missing
- No voice file: ask for three posts the author is happy with. Write one draft, take the corrections, then write the next.
- A fact in the draft has no source: cut it or ask. The author's name is on it.
- Nothing in the niche beat its usual this week: use a question from the author's own comments or calls.
- The author hasn't approved by the posting time: the post waits. It is never published to keep a calendar.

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
python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 30 --min-accounts 1 --today 2026-12-21
python3 scripts/content_numbers.py calls --items examples/my-posts.csv
python3 scripts/slop_check.py examples/draft.md
```

## Never
- Post, comment, send a DM or change a DM automation without the author's yes.
- Use someone else's personal numbers as the author's own.
- Ask for the keyword in the post's text.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one post from idea to comments, niche posts and past posts. All made up.
- `scripts/`: `content_numbers.py`, `slop_check.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
