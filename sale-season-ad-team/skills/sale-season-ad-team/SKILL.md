---
name: sale-season-ad-team
description: "Six agents that prepare a big sale period's paid ads from what someone already paid to scale last season: find the ads that ran longest, read the page behind each, keep the angle and drop the ad, rebuild it for your products and offer, launch it cleanly, and read results with a three-day rule before scaling. Use when planning Black Friday, a launch week or any seasonal paid push."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Sale season ad team

Six agents with one shared rule: copy only what someone already paid to keep running, then rebuild it as your own. They look up which ads in your space stayed live longest last season, study the page each one sent people to, take the underlying angle (not the ad), remake it around your products and offer, put it live and read how it does. A person approves the briefs, the copy, the launch and every budget change.

## Start by asking
1. Which sale period, which products, what offer, and how much stock of each?
2. Which competitors and niche brands should we read?
3. What is the target cost per sale and the blended return floor for the season?
4. Who approves briefs, copy, the launch and budget changes?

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

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/ad_launch_check.py --plan launch.csv --campaign-budget 500 --naming 'BF_[A-Za-z0-9_-]+'
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py funnel --ads funnel.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 30 --spend-gate 60 --stable-days 3
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py guard --mer 2.9 --mer-floor 3.0 --cac 31 --cac-target 30 --stock 120 --stock-min 200
```

## Never
- Copy another brand's ad wording, visuals or name.
- Launch, pause, scale or change a budget without a person's yes.
- Push a product whose stock is under its minimum.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
