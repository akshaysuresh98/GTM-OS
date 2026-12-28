---
name: product-visuals-brain
description: "Use when AI product images look generic or don't match the real product, or someone wants prompts for a product being worn or used: chooses pose, camera position, light and setting before prompting, fills a prompt template, and checks each image against the real product photo. Comes with wording to paste for 14 poses, 7 camera angles and 7 kinds of light. For colours, claims, tone and other brand rules use brand-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# Product visuals brain

Weak AI product images usually come from a vague prompt that leaves pose, angle and light to chance. This brain decides them up front and checks the result against the real product before anything is published.

**Use another skill when:** the question is brand rules rather than one product's images (brand-brain), or finding ad ideas (ad-brief-workflow).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which products, materials and colours, and which photo is the source of truth?
2. Which looks suit the brand (studio, outdoor, natural light)?
3. Which image tool is used, and who approves images?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Prompt writer | per request | the image tool, then the image checker |
| Image checker | per image | a person to approve |

## Role rules
### Prompt writer
- Fills every slot of `rules/prompt-template.md` (product, wearer, pose, camera, light, setting, framing, what must stay true) and attaches the product photo and a photo of it in use. Takes the pose, camera and light lines from `references/ready-wording.md` and swaps the words in brackets. Changes one slot at a time between attempts.

### Image checker
- Runs the checks in `rules/checks.md`; an image that changes the product's colour, cut, logo or texture is rejected, not retouched into a claim.

## The brain
`templates/brain/` holds the layout. Copy it, then fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Poses, camera angles and light come with starter sets: keep what suits the brand and delete the rest. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## What you hand over
- The filled brain: six to ten poses, two or three angles and lights the brand uses, and what is never done.
- Per image: the filled prompt, the image, and the check result line by line. `examples/prompt-and-check.md` is a finished one.
- Rejected images with the reason, so the prompt gets fixed instead of the picture.

## If something is missing
- No clean photo of the real product: stop and ask for one. A text description isn't enough to check against.
- The image tool can't take a reference photo: use it for scenes without the product, and add the real product photo afterwards.
- A detail can't be seen in the product photo (the back, the lining): don't show it.
- The image shows a person: use a model the brand has agreed to, or an invented one that resembles nobody real.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/brain_scaffold.py check --kind product-visuals --dir templates/brain           # exit 1: lists what is still to fill in the empty layout
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Publish an image that shows the product differently from the real product photo.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/brain/`: the empty layout. Copy it to where your team keeps files, or lay out a new one with `scripts/brain_scaffold.py make --kind product-visuals --out <new folder>`.
- `references/ready-wording.md`: lines to paste for each pose, angle and light, and what tends to go wrong.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/prompt-and-check.md`: a filled prompt, two attempts and their checks. Made up.
- `scripts/`: `brain_scaffold.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists options.
