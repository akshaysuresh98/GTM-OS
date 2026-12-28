---
name: linkedin-post-team
description: "Use when someone wants LinkedIn posts that bring calls rather than impressions: finding posts far above their author's usual, breaking a winner down line by line, writing openings with named frameworks, ghostwriting in the author's voice, editing out machine-writing tells, briefing the visual, and ranking posts by booked calls with a swipe file and tracker. For a simple weekly posting rhythm use linkedin-content-team; to turn commenters into leads use lead-magnet-machine."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# LinkedIn post team

Seven agents pass a post from research to the analyst, and the author checks and approves each step. Posts are judged by the calls they book, then leads, then comments.

**Use another skill when:** you want a lighter weekly rhythm with comment handling (linkedin-content-team), or giveaways and commenter tiers are the point (lead-magnet-machine).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Whose voice: paste their best posts, their words, the words they never use, and their own numbers.
2. Which topics, and which authors in the niche to read?
3. Which DM tool and booking tool, and can resource links carry the commenter's name so visits tie back to leads?
4. Who approves drafts?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Step | Role | Hands to |
|---|---|---|
| 1 | Researcher | breakdown agent |
| 2 | Breakdown agent | opening writer, ghostwriter |
| 3 | Opening writer | you pick, then the ghostwriter |
| 4 | Ghostwriter | editor |
| 5 | Editor | you, then the designer |
| 6 | Designer | you |
| 7 | Analyst | researcher and opening writer, weekly |

## Role rules
### Researcher
- Judges each post against what that author normally gets (their recent median), weighing comments above reactions. Keeps only posts on your subjects, read by people like your buyers, that hand over a resource, walk through a method or show an outcome. Records the first line exactly, the counts as seen that day, and a link per row. Observes only; it never reacts, comments or publishes.

### Breakdown agent
- Lays out the standout post in full and tags the role each line plays: hook, turn, problem, set-up for the list, list entry, specific moment, who keeps the final say, contents of the giveaway, ending.
- Fills the swipe file: opening framework, visual format, promise, the reason it works said simply (an insight or a hot topic it rides), and the shape (characters, lines, list markers). Lists questions and objections that repeat in the comments, word for word. Never reuses the author's personal numbers.

### Opening writer
- Writes ten, keeps three. Labels every opening with a framework from `references/openings.md` (proof by proximity, teach the workflow, giving away your system, a solo result, new tool new job, a reluctant secret, calling out the problem, or a classic direct-response one) and builds from buyer words in the opening bank, each with its source.

### Ghostwriter
- Roughly a screen of text over a couple of dozen short lines, mostly brief sentences with one thought each, addressed to the reader directly; mention the tool once, only after the method is clear. Back every insight with a real source, keep every item on topic, and avoid repeating a charged word. Put the trigger word on the image and make sure the DM automation isn't already using it.

### Editor
- Reads the draft as its audience would, then goes line by line against the machine-writing checklist: verbless fragments piled up, sentences opening with a pointing "that's", contrast tags tacked on the end, a zinger after each sentence, inflated importance, trailing participle clauses that pretend to add depth, ad-speak, unnamed experts, a fancy verb where "is" would do, the "not only, but" pattern, lists that always run to three, rotating synonyms, dashes used for drama, heavy bold, typographic quotes, assistant boilerplate, padding, over-hedging and cheerful generic sign-offs.
- Rewrites without changing meaning, structure or the chosen opening: merges punch lines into the sentence before, joins ideas the way people talk, prefers the plain word, and leaves intentional style alone. Cuts any claim with no source, and checks the numbers match across post, keyword and DMs.

### Designer
- Square canvas, the promise as the title, a band at the bottom with the author and the keyword, real logos and files, dense but readable, two fonts at most, text on coloured blocks in white or ink. Animations keep the static's layout, move in reading order and loop cleanly.

### Analyst
- Updates the tracker for the past month (views, comments, reactions, leads, replies, and calls traced back through the giveaway link). Repeat what produced calls, keep what produced leads but not calls with a fresh hook, drop what produced few leads, quoting the figure each time. Notes which structures and images performed and which buyer phrases recurred. Leaves posts and DM automations untouched.

## What you hand over
- Per post: the breakdown it learned from, ten openings with their framework, the draft, the editor's changes and the visual brief, each waiting for a yes. `examples/breakdown-and-openings.md` is a finished one.
- The swipe file, opening bank and tracker, up to date.
- Weekly: repeat, new hook, or drop, with the number behind each.

## If something is missing
- The author's usual isn't known: take the median comments of their last ten posts. Fewer than five posts, skip them.
- Calls can't be traced to a post: ask callers what they read, and rank on leads until links carry a name.
- An opening has no buyer words behind it: label it "ours, untested".
- The editor's change would alter a fact or the chosen opening: ask, don't change it.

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
python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 14 --min-accounts 1 --today 2026-12-21
python3 scripts/slop_check.py examples/draft.md
python3 scripts/content_numbers.py calls --items examples/post-tracker.csv
```

## Never
- Post, or change a DM automation, without the author's yes.
- Paraphrase a quoted post or comment, or present another author's numbers as ours.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/openings.md`: eight opening frameworks with the shape, an example and when each one fails.
- `templates/opening-bank.csv`, `templates/swipe-file.csv`, `templates/post-tracker.csv`: the shared tables.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a breakdown with openings, a draft, niche posts and a tracker. All made up.
- `scripts/`: `content_numbers.py`, `slop_check.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
