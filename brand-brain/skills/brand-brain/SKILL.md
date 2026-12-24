---
name: brand-brain
description: "Use when creative work keeps drifting off brand, or an agent is about to make brand images, ads or copy: a shared folder for the product catalogue, allowed and banned claims with proof, colours and type, the current collection, shot list, references, tone and ads that worked, plus a moodboard and a visual agent that read it. For images of a product being worn or used use product-visuals-brain; for ad results memory use paid-ads-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Brand brain

A chat model forgets the brand every time. This brain gives it the catalog, the rules and the winners, so a request turns into on-brand drafts that a person picks from.

**Use another skill when:** the problem is AI product photos that don't match the real product (product-visuals-brain), or which ads worked and why (paid-ads-brain).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which claims are allowed, and what proves each?
2. Which colours, fonts and shot rules are fixed?
3. Which ads worked best, and why?
4. Who approves directions and final assets?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Moodboard agent | per request | a person: pick a direction |
| Visual agent | after a direction is picked | a person: approve assets |

## Role rules
### Moodboard agent
- Builds two or three directions from the shot list, references and the collection brief; states which rule each follows, what it would cost to shoot, and which past winner it is closest to.

### Visual agent
- Produces only the approved direction, sized per channel; every claim checked against the claims file; approved assets and new winners go back into the brain.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Start with `products/claims.md`: it is the one that causes trouble when it is wrong. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled brand folder, with every claim beside its proof or marked "don't say".
- Per request: two or three directions that each name the rule and reference they follow, for a person to pick from. `examples/two-directions.md` is a finished one.
- After the pick: files per channel size, and the claims check for each.

## If something is missing
- A claim has no proof on file: it doesn't go in the asset. Offer the nearest one that does.
- Colours or fonts exist only as pictures: ask for the codes and font files. Don't read them off a screenshot.
- The request breaks a rule (new colour, banned word): make the version that follows the rule, and say which rule the other one would need changed.
- No winners recorded yet: say the direction is untested.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind brand --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Use a claim that isn't in the claims file, or a colour or font outside the brand kit.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind brand --out <new folder>`.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/two-directions.md`: a request, two directions, the pick and the claims check. Made up.
- `scripts/`: `brain_scaffold.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists options.
