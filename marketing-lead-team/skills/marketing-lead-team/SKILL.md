---
name: marketing-lead-team
description: "Use when setting up an agent-run marketing function with one lead over ads, creative, content, email, pages, positioning and reporting desks, or when asked for a weekly marketing review, desk briefs, a mid-week budget check, or a decision log. For the paid social desk alone in more depth use paid-social-team; for an online store run on margin use ecom-growth-desk; for sales work use lean-gtm-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Marketing lead team

A lead agent sets the plan and reads back the results; seven desks carry it out. The lead suggests and records, a person approves. Money, brand and anything sent out need that approval. All desks work from one shared context file, which keeps ads, posts, emails and pages consistent.

**Use another skill when:** paid social is the only live channel (paid-social-team), you run a store and margin decides (ecom-growth-desk), or the work is sales rather than marketing (lean-gtm-team).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What is the business result that pays the bills (sale, signup, booked call), and its target cost?
2. What is this month's spend plan, and the floor for blended return on spend?
3. Which channels are live (paid social, email, LinkedIn, site), and where does the team approve work?
4. Is there a shared context file with the ICP, offer, proof and competitors? If not, the positioning desk writes it first, with the team, by hand.


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Does | Hands to | Waits for a yes on |
|---|---|---|---|---|
| Marketing lead | Monday review, Thursday budget check | reads every desk's output, writes the review and one brief per desk, keeps the decision log | each desk | every proposal |
| Paid ads desk | weekday mornings | a verdict per ad from the decision rules | lead, creative desk | every pause, scale or budget change |
| Creative desk | Monday, then during the week | what competitors keep paying for, briefs, then files | launcher (paid ads desk) | copy before any image is made, paid generation |
| Content desk | during the week | the giveaway post loop: post, keyword, DM, two follow-ups | lead | every post and DM |
| Email desk | before each send | sends planned around offers and stock | lead | every send |
| Landing pages desk | when a page or its traffic changes | matches each page to how aware its visitors are | lead | every page change |
| Positioning desk | Friday | keeps the shared context true from calls and won and lost deals | every desk | every change to the context file |
| Reporting desk | weekday mornings, Monday memo | spend, cost per result, blended return, pacing; the three numbers that cost the most | lead | nothing; it only reports |

## Role rules
### Marketing lead
- Start-of-week review, built from identical exports every time so that any shift reflects the business and not the method: results versus target, the three numbers costing most, each desk's output, how last week's calls played out, and the new suggestions with the figure each should move.
- Thursday budget check: spend against plan, cost per result against target, blended return against its floor. Nothing new is pushed while a check fails.
- One brief per desk after the review: what to do, why, the number it should move, and what needs a yes first.
- After every yes or no, one line in the decision log (`templates/decision-log.csv`): date, decision, reason, numbers, who decided, when to look again. Read the log before proposing, and never bring a decision back without a new reason.

### Paid ads desk
- Full days only; allow for late conversions on the last day or two.
- Walk the funnel in order (clicks, page arrivals, the middle action, the paying result) but judge each ad by what the paying result costs, not by an early metric.
- An ad under its spend gate (often about twice the target cost) is unread, not losing.
- Stop quickly when an early signal is clearly bad; grow slowly, only after the paying result has held its cost for several days, raising by roughly a fifth to a third at a time. Stopped ads are switched off and kept, not removed.
- Log each verdict. Pass each winning ad to the creative desk so it can be rebuilt in a format not yet tried.

### Creative desk
- A competitor ad that runs for weeks and is copied across campaigns is one they pay to scale. Read the last 7 days next to the last 30 before calling anything new.
- Check the test log before briefing: an angle that already lost comes back only with a named reason.
- Write each brief so it can be judged afterwards: the audience, the angle, the evidence for it, what result counts as a win, and what a loss would tell us. Keep one idea per ad set with a handful of truly different versions and several first lines taken from how customers talk.
- Copy is approved before any image is generated; paid generation states its cost first. Feed and story sizes are composed separately.

### Content desk
- Offer something useful the reader can apply today and show a single trigger word on the image (the text itself doesn't ask for it). Whoever comments gets the resource by DM plus one question about their current approach; if they stay silent, nudge at most twice, a day apart.
- Numbers in the post, keyword, DM and follow-ups match, and are the author's own or credited.

### Email desk
- Plan sends around the offer calendar; ads keep the evergreen offer and the deepest discount stays with the list.
- Check stock for every product a send pushes; a product under its threshold is flagged and not pushed.
- The offer, guarantee and stock line read the same in email, ads, site and support.

### Landing pages desk
- Name the visitors' awareness first, then the page type and copy length, then test inside that frame. Colder visitors need a longer page that teaches the problem; buyers who are ready need a short offer page.

### Positioning desk
- Keeps one line on what we do, the ICP and who we turn down, the offer and guarantee, sourced proof, and per competitor: when we meet them, why we win and lose (from real deals), what to say and never say.
- Each Friday: propose changes with their source, flag contradictions, list the facts nobody has confirmed, and wait.

### Reporting desk
- Same format every day. Every number names its source; one that can't be sourced is "n/a".
- Cost per result comes from the system of record (payments, store, CRM), not the ad platform's own count.
- Writes into the finance sheet's input columns only, never over a formula.

## What you hand over
- Monday: the review, results against target, the three costliest numbers, how last week's decisions turned out, and one brief per desk. `examples/monday-review.md` is a finished one.
- Thursday: the budget check, pass or hold.
- After every yes or no: one line in the decision log.

## If something is missing
- No target cost or no floor: the review reports numbers without verdicts, and asks for both first.
- A desk has no data this week: write "no data" and why. Don't carry last week's number over.
- The context file is missing or old: the positioning desk goes first; no other desk starts new work.
- The platform and the store disagree: use the store, and show the gap.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.
People who commented asked for the resource, so they may have it. Anyone on the list still gets nothing.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns).

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80      # paid ads desk
python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv                                         # where the funnel breaks
python3 scripts/ad_decision.py memo --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --plan 600 --spend-to-date 730
python3 scripts/ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55       # Thursday check, before any push
python3 scripts/ad_decision.py pages --pages examples/lp-pages.csv                           # exit 1: the sample pages don't match their stage
python3 scripts/ad_decision.py fading --weekly examples/ads-weekly.csv     # exit 1: one angle is wearing out
python3 scripts/slop_check.py examples/monday-review.md                                      # any copy before review
```

## Never
- Change a budget, pause or launch an ad, publish a page, post, or send an email without a person's yes.
- Use a claim, number or customer name that isn't in the shared context file.
- Let a desk work from something that contradicts the context file; ask the positioning desk.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/decision-log.csv`: one line per decision.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a Monday review, and ad and page exports. All made up.
- `scripts/`: `ad_decision.py`, `slop_check.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
