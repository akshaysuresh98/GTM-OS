---
name: paid-social-team
description: "Use when a team spends on paid social and wants agents for the whole loop: reading competitors' ads, finding angles in customers' words, writing briefs as bets, making creative, checking a launch, giving daily verdicts, checking ad copy against platform rules, auditing the ad account's settings, reporting and logging what each test taught. For briefs only use ad-brief-workflow; for the memory of past tests use paid-ads-brain; for a sale period use sale-season-ad-team; for a store run on margin use ecom-growth-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# Paid social team

Eight agents, one job each, from what competitors pay to scale to scaling your own winners. They decide on the cost of the business result, not on cheap metrics, and every launch, pause and budget change waits for a person.

**Use another skill when:** you only need briefs (ad-brief-workflow), a sale is coming (sale-season-ad-team), or short organic videos come first (ugc-team).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. What is the business result (sale, signup, booked call), its target cost, and the spend gate before an ad is judged (often about twice the target)?
2. How is the account built (one budget shared across ad sets, or a budget per ad set), and what is your naming convention?
3. Where are results recorded outside the ad platform (store, payments, CRM, analytics), and where is the test log?
4. Who approves briefs, copy, launches and budget changes?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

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
- Facts with links only; never stores the media. Public ad libraries mostly show ads that are live today, so save what you see: an ad that ends can disappear from them.

### Angle finder
- Gathers word-for-word customer language from reviews (the poor ratings as well), comment threads, support tickets, call notes, community forums and rivals' long-running ads. Each quote is stored with the speaker, where it came from, a link, a date, its kind (pain, want, doubt, something they tried that failed, the moment that pushed them) and a theme.
- A theme earns a test only when at least two unrelated sources raise it, and a person does that count. Either push harder on a theme already live or open a new one; a theme heard once waits.

### Brief writer
- Searches the test log (`templates/test-log.csv`) first: a lost angle returns only with a named reason; a past winner is an iteration, not a new test.
- States the bet in writing (audience, angle, supporting evidence, the result that would confirm it, the lesson if it fails) and the buyer's awareness level; keeps each ad set to a single idea with a handful of clearly different treatments and several first lines drawn from customer language.

### Creative maker
- Gets the copy approved before any image is made; states the count and cost before paid generation.
- Reuses the skeleton of a format that works and swaps what goes in it; leaves text as layers someone can edit; lays out the feed and vertical versions on their own; names files by audience, angle and format. Rebuilds every winner in a format not yet used.

### Launcher
- Before a batch: every line of copy, picture, script and page goes through `references/ad-rules-and-settings.md`, part 1, and a person signs the verdict. When taking over an account and once a quarter: part 2, the settings.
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

## What you hand over
- Weekday mornings: a verdict per ad with its deciding number, and what waits for a yes. `examples/morning-post.md` is a finished one.
- Per launch: one recap, checked row by row, with the start time to confirm.
- Fridays: tests closed, lessons, what's fading, and one draft brief.
- Per batch: a verdict per ad (ready, change this line, or ask someone who knows the law). Per quarter: the account's settings against what you want, with purchases compared to the store.

## If something is missing
- No spend gate or target agreed: agree both before the first verdict. Until then, report only.
- Results outside the platform can't be matched to ads: compare ads with platform numbers, judge the account on the store's total, and say so.
- A launch has no written bet: it doesn't launch.
- Yesterday isn't a full day yet: read up to the day before.

## Checks
Run these from this skill's folder. They work as written on the sample files; put your own export in place of the `examples/` file (same columns). `--now` is there only because the sample dates are fixed, so leave it off for your own files.

```bash
python3 scripts/schedule_check.py lint --jobs templates/jobs.csv                   # the schedule: owners, approvers, caps
python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30
python3 scripts/ad_checks.py words examples/ad-copy.txt                            # exit 1: seven things to look at before launch
python3 scripts/ad_checks.py account --settings examples/account-settings.csv --platform-purchases 131 --store-orders 100   # exit 1: settings to fix, orders counted twice
python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv
python3 scripts/ad_decision.py stages --ads examples/ads-stages.csv
python3 scripts/ad_decision.py fading --weekly examples/ads-weekly.csv     # exit 1: one angle is wearing out
python3 scripts/ad_decision.py memo --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --plan 600 --spend-to-date 730
python3 scripts/content_numbers.py angles --quotes examples/angle-quotes.csv     # themes with two or more independent sources
```

## Never
- Publish, pause, scale or change a budget without a person's yes.
- Judge an ad on click rate or cost per click alone, or call a winner on one day.
- Put any claim, figure or product feature in an ad unless the brief or the product documents back it.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `references/ad-rules-and-settings.md`: what gets ads turned down, with sources, and the account settings to start from.
- `templates/account-settings.csv`: the settings to look up, with a place for the reason when yours differ.
- `templates/test-log.csv`: one line per test, written before it spends and closed after.
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a morning post, and ad, launch and quote exports. All made up.
- `scripts/`: `ad_checks.py`, `ad_decision.py`, `ad_launch_check.py`, `content_numbers.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
