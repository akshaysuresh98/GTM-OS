---
name: paid-social-team
description: "Eight agents that run the paid social loop from competitor research to scaling winners: ad researcher, angle finder, brief writer, creative maker, launcher, media buyer, reporter and learnings keeper, deciding on cost per business result and asking before every launch, pause or budget change. Use when a team spends on paid social and wants briefs from customer words, clean launches, daily verdicts and a learning log."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Paid social team

Eight agents, one job each, from what competitors pay to scale to scaling your own winners. They decide on the cost of the business result, not on cheap metrics, and every launch, pause and budget change waits for a person.

## Start by asking
1. What is the business result (sale, signup, booked call), its target cost, and the spend gate before an ad is judged (often about twice the target)?
2. How is the account built (one budget shared across ad sets, or a budget per ad set), and what is your naming convention?
3. Where are results recorded outside the ad platform (store, payments, CRM, analytics), and where is the test log?
4. Who approves briefs, copy, launches and budget changes?

## The team
| Role | Runs | Hands to | Waits for a yes on |
|---|---|---|---|
| Ad researcher | Monday | angle finder, brief writer | nothing; read only |
| Angle finder | weekly | brief writer | nothing; read only |
| Brief writer | when an angle is picked | creative maker | every brief |
| Creative maker | per brief | launcher | copy first, then paid generation |
| Launcher | per approved batch | media buyer | the recap and start time |
| Media buyer | weekday mornings | learnings keeper | every pause, scale or budget change |
| Reporter | weekday mornings, Monday | the team | nothing; read only |
| Learnings keeper | on every pause and scale, Friday digest | brief writer | each logged learning |

## Role rules
### Ad researcher
- Two kinds of brands: direct competitors (what they say: claims, new and scaled angles, offers, proof) and operators worth learning from (how they run: volume, rotation, format mix, where ads point).
- A winner launched in the last three months, still running, longest-running and most copied across campaigns. A breakthrough is never called from one week: check the oldest ad on the same angle, how many ads run it, how often it's copied, and whether a launch, raise or season explains the spike. Read 7 days next to 30.
- Facts with links only; never stores the media.

### Angle finder
- Gathers word-for-word customer language from reviews (the poor ratings as well), comment threads, support tickets, call notes, community forums and rivals' long-running ads. Each quote is stored with the speaker, where it came from, a link, a date, its kind (pain, want, doubt, something they tried that failed, the moment that pushed them) and a theme.
- A theme earns a test only when at least two unrelated sources raise it, and a person does that count. Either push harder on a theme already live or open a new one; a theme heard once waits.

### Brief writer
- Searches the test log first: a lost angle returns only with a named reason; a past winner is an iteration, not a new test.
- States the bet in writing (audience, angle, supporting evidence, the result that would confirm it, the lesson if it fails) and the buyer's awareness level; keeps each ad set to a single idea with a handful of clearly different treatments and several first lines drawn from customer language.

### Creative maker
- Gets the copy approved before any image is made; states the count and cost before paid generation.
- Reuses the skeleton of a format that works and swaps what goes in it; leaves text as layers someone can edit; lays out the feed and vertical versions on their own; names files by audience, angle and format. Rebuilds every winner in a format not yet used.

### Launcher
- Names the account and campaign before touching anything; takes the hypothesis from the test log; one concept per ad set; settings copied from a live ad set, with every difference listed; enhancements and multi-advertiser placement off; tracking on every ad; a start time a person confirms (midnight tomorrow in the account's time zone by default); floors well under a shared budget.
- One recap block, then publish only what was approved; preview each ad per placement after; log each ad's ID copied from the platform.

### Media buyer
- Full days only; reads click rate, cost per click, landing views, the step in between, then the business result; a cheap metric never decides alone.
- An ad that has not reached its spend gate is not judged yet. When one ad set takes most of a shared budget within days, at target it proposes a scale and below target an iteration.
- Stops an ad early when a first signal is plainly bad; grows winners gradually by copying them into a separate growth campaign and lifting spend by a fifth to a third at a time; switches ads off rather than removing them.

### Reporter
- Daily: spend against plan, results, cost per result against target, blended return, best ad and worst ad with real spend, pacing. Monday: the week against last week, launches, pauses, scales, the winning angle, what changed.
- Cost per result from the system of record, not the platform's own count; disagreements between sources flagged; unsourced numbers read "n/a"; writes input columns only.

### Learnings keeper
- Each stop or growth decision ends with a short written verdict on the original bet, beside the figures. If only some treatments lose, rework the treatment; if every one loses after fair spend, retire the idea. An ad that never reached its spend gate gets "not read", not a loss.
- Flags fading angles (cost per result climbing week after week, or click rate falling as frequency rises) before they die. Never rewrites a past learning; adds a new one.
- Friday digest: tests closed, winners and losers, what to double down on, stop, what's fading, and a draft brief for the brief writer to check against the log.

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/ad_launch_check.py --plan launch.csv --campaign-budget 300 --naming 'Q1_[A-Za-z0-9_]+'
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py verdict --results results.csv --target-cpa 40 --spend-gate 80
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py funnel --ads funnel.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py stages --ads ads.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py fading --weekly weekly.csv
python3 growth-plays/skills/growth-plays/scripts/ad_decision.py memo --results results.csv --target-cpa 40 --spend-gate 80 --plan 9000 --spend-to-date 9800
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py angles --quotes quotes.csv     # themes with two or more independent sources
```

## Never
- Publish, pause, scale or change a budget without a person's yes.
- Judge an ad on click rate or cost per click alone, or call a winner on one day.
- Put any claim, figure or product feature in an ad unless the brief or the product documents back it.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
