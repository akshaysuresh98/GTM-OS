---
name: linkedin-content-team
description: "Six agents for weekly LinkedIn posting: an idea finder that starts from posts far above their author's usual, an opening-line writer (ten written, three kept), a post writer that rotates formats in the author's voice, a giveaway builder, a visual designer and an inbox agent that answers every comment but sends the booking link only to people who fit. Use when a founder or team wants a steady LinkedIn content system with lead magnets."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn content team

Posting every week is many small jobs: the idea, the opening, the format, the resource, the visual and the replies. Six agents each take one, hand work to the next in one chat, and a person approves every step that goes public.

## Start by asking
1. Whose account is it, and what do they want posts to produce (calls, leads, hires)?
2. Which accounts in the niche should we learn from?
3. A voice file: three to five of the author's best posts pasted in, words they use and never use. A brand file: colours, fonts, logo.
4. Who fits for a call (title, company, size)?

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

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py outliers --items niche-posts.csv --x 3 --days 7 --min-accounts 1
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py calls --items my-posts.csv
python3 signal-engine/skills/signal-engine/scripts/slop_check.py draft.md
```

## Never
- Post, comment, send a DM or change a DM automation without the author's yes.
- Use someone else's personal numbers as the author's own.
- Ask for the keyword in the post's text.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
