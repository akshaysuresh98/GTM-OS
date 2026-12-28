---
name: creator-program-method
description: "Use when a consumer brand wants creators to carry more of its growth: sourcing small creators, pricing a creator deal against paid reach, writing outreach or an outcome brief, setting the bar for shop affiliates and samples, or judging whether the creator programme works. For organic short-video testing use ugc-team; to study a competitor's creator ads use creator-ads-library-method."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Creator program method

Brands that scale with creators run it like a sales floor: many small creators, fast outreach, a fair price set from paid reach, and freedom in how the video is made. This module sets out the method and the numbers behind it.

**Use another skill when:** you want to find and test video formats on short-video platforms (ugc-team), study another brand's creator ads (creator-ads-library-method), or only need one price (creator_price.py in growth-plays).

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What do you pay per thousand views on paid social for the same audience?
2. Which shop platform, if any, and what are its fees?
3. Who signs creator deals and approves samples?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Scout | weekly | outreach |
| Outreach | daily | a person to approve |
| Brief writer | per creator | the creator, after approval |
| Program reader | monthly | the team |

## Role rules
### Scout
- Looks outside the team's own feed and favourites (`references/program.md`, step 1); keeps creators whose existing videos already fit the format. Twenty names a week, each with its last ten videos' average views.

### Outreach
- Prices each deal against paid reach before the first message, so the team knows its ceiling; drafts only. One short message about their work, one clear offer, no script attached.

### Brief writer
- States the result wanted and the product moments that must appear; leaves the delivery to the creator. One page. If it tells them what to say word for word, it is a script: cut it.

### Program reader
- Judges the program on total sales and new-customer growth alongside paid, not on last-click credit alone; shop affiliates must clear the written bar before a sample.
- Reads it monthly in the same shape, and says when the evidence is too thin to call.

## What you hand over
- A shortlist with a price: creator, why they fit, average views, the fair price and the most you'd pay.
- Per creator: the outreach draft and a one-page outcome brief, waiting for a yes. `examples/creator-deal.md` is a finished one.
- Once a month: programme cost, new customers and total sales next to paid, and what to do more or less of.

## If something is missing
- No paid cost per thousand views yet: use the last 30 days of your own ad account for the same country. No ads at all: say the price is a guess and start with a product-only trade.
- A creator shows one viral video: price on the average of the last ten, and ask for a screenshot of their audience by country.
- No contact address in their profile: leave it blank. Never guess one.
- Nobody named to sign deals or approve samples: stop at the shortlist.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
python3 scripts/outreach_guard.py email first-email.txt --name "SENDER" --company "COMPANY" --address "POSTAL ADDRESS"   # a first email: who is writing, and a way to say no
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.
This covers messages to creators. It also holds for anyone who turned a deal down and asked not to hear from you again.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--today` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/creator_price.py --paid-cpm 12 --creators examples/creators.csv                    # exit 1: one asked price is five times fair
python3 scripts/ecom_numbers.py affiliates --creators examples/ecom-affiliates.csv                 # exit 1: two shop creators don't clear the bar for a sample
python3 scripts/content_numbers.py outliers --items examples/video-items.csv --today 2026-12-21    # formats that work from small accounts
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Agree a creator fee or send a sample without a yes.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/program.md`: scouting, pricing, outreach, the brief, the affiliate bar, the listing check and the monthly read.
- `templates/context.md`, `templates/jobs.csv`: what every role reads, and the starting schedule.
- `examples/`: creators, affiliates, videos and one deal from shortlist to brief. All made up.
- `scripts/`: `creator_price.py`, `ecom_numbers.py`, `content_numbers.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
