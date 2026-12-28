---
name: outbound-writing-desk
description: "Use when someone needs outbound written: cold email sequences for an individual contributor, a manager or a head of function, a LinkedIn message, a cold call script with answers to brush-offs, the right closing ask, a reply to a prospect, a weekly read of outbound results, a stress test of a campaign idea before it is built, the shape of a campaign (channels, steps, waits), or an offer or value proposition made clear. It writes; to find accounts and signals use signal-engine or signal-outbound-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.4.0"
  part-of: gtm-os
---

# Outbound writing desk

Most outbound copy fails because it is written for nobody in particular. This desk writes to one seniority, one problem and one signal at a time, always with real proof or none, and keeps an analyst reading the results.

**Use another skill when:** you need accounts and signals first (signal-engine, signal-outbound-team), the messages only go out on LinkedIn (linkedin-draft-outreach, signal-dm-system), or the deal is past the first call (deal-desk).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who do you sell to, at which seniority levels?
2. What real proof can be named (customers, results)?
3. Which channels (email, LinkedIn, phone), and who approves sends?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Definer | once, then quarterly | writers |
| Angle finder | per campaign | planner |
| Planner | per campaign | writers |
| Writers | per campaign | a person to approve |
| Caller prep | per call list | the caller |
| Reply handler | per reply | a person to approve |
| Analyst | weekly | the team |

## Role rules
### Definer
- ICP, personas and the offer in one line each, with the problem each persona feels. Builds the offer as in `references/offer.md`: what changes for the buyer, at three sizes, with every claim sorted by its proof.

### Angle finder
- Triggers and pains with sources; one angle per campaign. Runs the idea stress test before anyone writes: two noes stop the campaign.

### Planner
- Channels, steps, waits and what stops them, from `references/campaign-shape.md`, checked with `scripts/campaign_shape.py` before anyone writes. Your own past results win over the starting rules.

### Writers
- Sequences per seniority as in `references/sequences-calls-asks.md`; one problem per email; closing asks rotate by type; drafts pass the draft gate and the slop check.

### Caller prep
- A six-part call script with pauses marked and one short question per brush-off, from the same reference file.

### Reply handler
- Answer first, one question at most, nothing unconfirmed.

### Analyst
- Rates the week against the team's own history and names the step where the funnel drops.

## What you hand over
- Once, then quarterly: the offer at three sizes and the claims in four piles. `examples/offer.md` is a finished one.
- Per campaign: one line each for who, problem, offer and signal, the plan step by step, then the sequence for each seniority, each email under its limit. `examples/sequences.md` has all three.
- Per call list: the six-part script and the brush-offs, on one page.
- Weekly: where the funnel drops against your own history and the one thing to change.

## If something is missing
- No proof you may name: write without proof. Ask a sharper question instead of adding a softer claim.
- No signal for a person: write to the problem their role usually has, say it's a role-based message, and send fewer.
- The seniority isn't clear from the title: write the manager version.
- Fewer than five past campaigns: rate against targets you wrote down first (`--targets`).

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
python3 scripts/campaign_shape.py check examples/campaign-plan.csv --people 140      # the plan: steps, waits, stops, list size
python3 scripts/draft_gate.py check examples/head-email-1.txt --type first-email --proof examples/proof.md
python3 scripts/draft_gate.py check examples/head-email-2.txt --type follow-up --proof examples/proof.md
python3 scripts/slop_check.py examples/head-email-1.txt
python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv   # exit 1: replies are fine, few are positive
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Invent a metric, result or customer; with no proof, write without proof.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/sequences-calls-asks.md`: what changes by seniority, the three-email shape, the call script, brush-offs, closing asks by situation, reply rules, and the idea stress test.
- `references/offer.md`: from what it is to what changes, three sizes, and which claims to lead with.
- `references/campaign-shape.md`: shapes to start from, waits, and what to do when something happens on the way.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: three sequences for one campaign, two of the emails as files, an offer, a campaign plan (and a weak one), and campaign results. All made up.
- `scripts/`: `campaign_shape.py`, `draft_gate.py` (uses `slop_check.py`), `own_history.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
