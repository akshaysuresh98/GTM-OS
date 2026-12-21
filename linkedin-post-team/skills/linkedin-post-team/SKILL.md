---
name: linkedin-post-team
description: "Seven agents that write LinkedIn posts the way a newsroom would: a researcher that finds posts far above their author's usual, a breakdown agent that labels every line of a winner, an opening writer with named frameworks, a ghostwriter in the author's voice, an editor with an AI-tells checklist, a designer and an analyst that ranks posts by booked calls, with a swipe file, opening bank and post tracker. Use when someone wants posts that book calls rather than collect impressions."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn post team

Seven agents pass a post from research to the analyst, and the author checks and approves each step. Posts are judged by the calls they book, then leads, then comments.

## Start by asking
1. Whose voice: paste their best posts, their words, the words they never use, and their own numbers.
2. Which topics, and which authors in the niche to read?
3. Which DM tool and booking tool, and can resource links carry the commenter's name so visits tie back to leads?
4. Who approves drafts?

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
- Labels every opening with a framework (proof by proximity, teach the workflow, giving away your system, a solo result, new tool new job, a reluctant secret, calling out the problem, or a classic direct-response one) and builds from buyer words in the opening bank, each with its source.

### Ghostwriter
- Roughly a screen of text over a couple of dozen short lines, mostly brief sentences with one thought each, addressed to the reader directly; mention the tool once, only after the method is clear. Back every insight with a real source, keep every item on topic, and avoid repeating a charged word. Put the trigger word on the image and make sure the DM automation isn't already using it.

### Editor
- Reads the draft as its audience would, then goes line by line against the machine-writing checklist: verbless fragments piled up, sentences opening with a pointing "that's", contrast tags tacked on the end, a zinger after each sentence, inflated importance, trailing participle clauses that pretend to add depth, ad-speak, unnamed experts, a fancy verb where "is" would do, the "not only, but" pattern, lists that always run to three, rotating synonyms, dashes used for drama, heavy bold, typographic quotes, assistant boilerplate, padding, over-hedging and cheerful generic sign-offs.
- Rewrites without changing meaning, structure or the chosen opening: merges punch lines into the sentence before, joins ideas the way people talk, prefers the plain word, and leaves intentional style alone. Cuts any claim with no source, and checks the numbers match across post, keyword and DMs.

### Designer
- Square canvas, the promise as the title, a band at the bottom with the author and the keyword, real logos and files, dense but readable, two fonts at most, text on coloured blocks in white or ink. Animations keep the static's layout, move in reading order and loop cleanly.

### Analyst
- Updates the tracker for the past month (views, comments, reactions, leads, replies, and calls traced back through the giveaway link). Repeat what produced calls, keep what produced leads but not calls with a fresh hook, drop what produced few leads, quoting the figure each time. Notes which structures and images performed and which buyer phrases recurred. Leaves posts and DM automations untouched.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py outliers --items niche-posts.csv --x 3 --days 14 --min-accounts 1
python3 signal-engine/skills/signal-engine/scripts/slop_check.py draft.md
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py calls --items post-tracker.csv
```

## Files
- `templates/opening-bank.csv`, `templates/swipe-file.csv`, `templates/post-tracker.csv`: the shared tables.

## Never
- Post, or change a DM automation, without the author's yes.
- Paraphrase a quoted post or comment, or present another author's numbers as ours.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
