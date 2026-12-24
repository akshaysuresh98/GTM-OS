---
name: sale-season-ad-team
description: "Use when planning paid ads for Black Friday, a launch week or any sale period: finding ads that others kept paying for, reading the page behind each, keeping the angle and dropping the ad, rebuilding it for your products and offer, checking the launch, and scaling only after three days on target. For the plan that ads, email, site and support share use sale-season-brain; outside a sale use paid-social-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# Sale season ad team

Six agents with one shared rule: copy only what someone already paid to keep running, then rebuild it as your own. They look up which ads in your space stayed live longest last season, study the page each one sent people to, take the underlying angle (not the ad), remake it around your products and offer, put it live and read how it does. A person approves the briefs, the copy, the launch and every budget change.

**Use another skill when:** you need the shared plan for ads, email, site and support first (sale-season-brain), or there's no sale (paid-social-team, ecom-growth-desk).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which sale period, which products, what offer, and how much stock of each?
2. Which competitors and niche brands should we read?
3. What is the target cost per sale and the blended return floor for the season?
4. Who approves briefs, copy, the launch and budget changes?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Step | Role | Hands to | Waits for a yes on |
|---|---|---|---|
| 1 | Researcher | page reader | nothing; read only |
| 2 | Page reader | angle writer | nothing; read only |
| 3 | Angle writer | you, then the creative maker | every brief |
| 4 | Creative maker | you, then the launcher | copy, and any paid generation |
| 5 | Launcher | you, then the media buyer | the launch and its start time |
| 6 | Media buyer | you | every pause and scale |

## Role rules
### Researcher
- Searches the public ad library for last season's sale weeks and keeps a short list, ten to twenty ads, ordered by how long each stayed live.
- Knows what the library can't show: Meta keeps ended commercial ads for a year only if they ran in the EU. So set the country to an EU market the brand sells in and look at ended ads; add your own account's winners from last season; add ads that are live today and started before last season; add what the team saved at the time. Start saving links now for next year.
- Records only what can be seen (start date, run length, how many copies), with the ad's link and where it leads. Saves no images or videos.

### Page reader
- The ad earns the visit; the page has to close the sale. For each winner: page type, the first screen's headline and offer word for word, whether it keeps the ad's promise, the offer, the proof, and clicks to checkout.
- Reads your own pages the same way and flags every page whose first screen breaks the ad's promise. When your clicks don't turn into sales, it calls a page problem before anyone touches the ad.

### Angle writer
- Keeps one problem, one promise and one offer per angle; never the wording, visuals or brand.
- Ties every angle to a product you sell, confirms the product delivers it and puts your own offer in. An angle with no matching product gets no brief.

### Creative maker
- Reuses the layout of the format that worked and replaces everything inside it. Words and prices stay editable so changing a price doesn't mean making a new image.
- Feed and story sizes are each composed on their own. Files are named angle, product, format.
- Uses only claims and figures from the brief or your product page, and says how many paid generations it needs and what they cost before running them.

### Launcher
- Builds each ad set around a single angle, keeps video and image ads in separate sets, copies settings from a set that is already live, switches off automatic creative changes and shared multi-brand placements, tags every ad for tracking, names everything by your scheme, and has a person confirm the start time.

### Media buyer
- Switches off quickly when early signs are bad, raises budget only after cost per sale has held on target for three days (and then gradually), and leaves everything else alone. A single strong day proves nothing.
- Keeps evergreen ads running beside the sale ads, and checks blended return, acquisition cost and stock before every budget step.

## What you hand over
- Four to six weeks before: the short list of angles with links, and which of your products each fits.
- Before launch: approved briefs and copy, the launch plan checked row by row, and the start time to confirm. `examples/angle-to-ad.md` follows one ad all the way.
- Every day of the sale: the guard, the verdicts, and what waits for a yes.

## If something is missing
- Last season's ads are no longer in the library: that's normal outside the EU. Use the fallbacks in the researcher's rules, and say how many ads you could and couldn't date.
- No product matches a strong angle: note it for the buyers. No brief.
- Stock isn't confirmed for a product: it isn't in the launch.
- Under two weeks to go: skip new angles and launch last season's own winners and the best evergreen ads with the sale line.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--now` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30
python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --stable-days 3
python3 scripts/ad_decision.py guard --mer 2.9 --mer-floor 3.0 --cac 31 --cac-target 30 --stock 120 --stock-min 200   # exit 1: all three fail, so the push waits
```

## Never
- Copy another brand's ad wording, visuals or name.
- Launch, pause, scale or change a budget without a person's yes.
- Push a product whose stock is under its minimum.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: one angle from the library to a launched ad, and ad and launch exports. All made up.
- `scripts/`: `ad_launch_check.py`, `ad_decision.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
