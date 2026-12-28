---
name: ugc-team
description: "Use when a brand runs or starts a user-generated or creator video programme on TikTok, Reels or Shorts: finding formats that already work from small accounts, breaking a video down shot by shot, mining hooks from real comments and reviews, writing one-format briefs, shortlisting creators, planning a clean test with account warm-up, and calling cut, keep or scale. For creator deals and affiliates at scale use creator-program-method; for paid ads use paid-social-team."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# UGC team

Seven agents, one job each, from formats that already work to next month's plan. They never invent a format: they find one that works, test it cleanly across creators, and let your own numbers decide. A person approves every brief, every creator contact and every final video.

**Use another skill when:** the work is pricing, contracts, samples and affiliates (creator-program-method), or studying a competitor's paid creator ads (creator-ads-library-method).

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which product, for which audience, on which platforms, and what business result do you track (clicks, installs, sales)?
2. Which competitors and creators should we watch?
3. Which creator platform, video log and shared calendar do you use?
4. Who approves briefs, outreach and final videos?


- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## The team
| Role | Runs | Hands to |
|---|---|---|
| Format finder | Monday | breakdown agent |
| Breakdown agent | per format | brief writer, hook miner |
| Hook miner | weekly | brief writer |
| Brief writer | per format | creator finder, launch planner |
| Creator finder | per brief | launch planner |
| Launch planner | weekly | numbers agent |
| Numbers agent | weekly | brief writer, launch planner |

## Role rules
### Format finder
- Look for outliers: videos that beat their own account's normal reach by a wide margin. When a famous account goes big, that tells you about the account; when a tiny account goes big, that tells you about the format.
- Logs link, account, followers, views, posted date, format and the opening line word for word. Outlier at about five times followers or usual views (change for your niche), from the last 90 days. Test a format only after at least three unrelated accounts have broken out with it; a single hit can be chance.

### Breakdown agent
- Transcribes each shot and spoken line, then marks the opening seconds, the setup, when and how the product enters the frame, the payoff, any call to action, and notes length, pace and who appears.
- Writes the reusable structure: what must stay (checked across at least two videos) and what can change.

### Hook miner
- Gathers what buyers actually wrote or said (comments, reviews including the harsh ones, messages, support tickets, calls, forums), each with where it came from, a link and a date. A theme counts as an angle when it turns up in two unrelated places.
- Turns each angle into three to five short openings (about a dozen words at most) built from buyers' own phrasing, after confirming the product truly delivers that promise.

### Brief writer
- Each brief covers a single format: creators vary the opening line but keep the structure. It checks the test log first, makes sure the product appears in every video, avoids any claim the product can't support, and records the hypothesis.

### Creator finder
- Prefers small creators who already film this kind of video over famous ones who would need coaching. Scores them out of 100: already makes the format 40, the people commenting look like your buyers 30, posts steadily 20, comes across clearly on camera 10; shortlists 70 and above. Uses typical views, not the one viral video. Only public contact details; a person reaches out.

### Launch planner
- One variable per video; each opening runs on at least two creators so it isn't judged on one person.
- A new account warms up for about a week before its first post, within the platform's rules. Posting times, delivery dates and late deliveries are tracked. No video posts without a person's yes on the final cut.

### Numbers agent
- Compares videos only at equal ages (two days and one week old) and only against your own earlier videos, split into thirds; outside benchmarks don't count. Top third on both reach and the business result: scale it. Middle third, or strong reach with a weak result: run another round with new openings. Bottom third after two rounds: drop it. Dropping a creator needs a person's yes.
- Prices each creator deal against the same reach bought as ads.

## What you hand over
- Per format: the proof it works (three unrelated small accounts), the shot list with what must stay, and hooks from buyers' words.
- Per brief: one format, two or more creators per hook, the calendar and what waits for a yes. `examples/format-brief.md` is a finished one.
- Weekly: cut, keep or scale per video, on your own numbers at the same age.

## If something is missing
- An account's usual views aren't known: compare with followers, and mark it as weaker proof.
- Fewer than three accounts have hit with a format: watch it, don't brief it.
- No result can be tied to a video (sale, install, click): rank on views, and don't call anything a scale.
- A creator hasn't agreed to disclosure or terms in writing: no brief goes out.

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
python3 scripts/content_numbers.py outliers --items examples/video-items.csv --today 2026-12-21
python3 scripts/content_numbers.py angles --quotes examples/angle-quotes.csv
python3 scripts/content_numbers.py matrix --plan examples/ugc-plan.csv --accounts examples/ugc-accounts.csv        # exit 1: two hooks on one creator, and a post before warm-up ends
python3 scripts/content_numbers.py calls --items examples/video-calls.csv
python3 scripts/creator_price.py --paid-cpm 12 --creators examples/creators.csv                                  # exit 1: one asked price is five times fair
```

## Never
- Contact a creator, post a video or change a creator's terms without a person's yes.
- Guess a contact address, or post on an account still warming up.
- Let a paid post go out without the advertising disclosure the platform and the law require.

Every role reads the same facts: a company brain folder if you have one (the company-brain skill makes one), otherwise `templates/context.md`, filled in. Put the job list through `scripts/schedule_check.py lint` before anything runs on a schedule.

## Files
- `templates/context.md`, `templates/jobs.csv`: what every role reads first, and the starting schedule.
- `examples/`: a format brief, and video, quote, plan and creator exports. All made up.
- `scripts/`: `content_numbers.py`, `creator_price.py`, `schedule_check.py`. Python 3, standard library only; `--help` lists columns.
