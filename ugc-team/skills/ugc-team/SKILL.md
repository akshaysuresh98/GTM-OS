---
name: ugc-team
description: "Seven agents for a user-generated video program: find formats that already work through outliers from small accounts, break winners down shot by shot, mine hooks from real words, write one-format briefs, shortlist small creators, plan clean tests with warm-ups, and call cut, keep or scale on your own history. Use when a brand runs or starts a UGC or creator video program on TikTok, Reels or Shorts."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# UGC team

Seven agents, one job each, from formats that already work to next month's plan. They never invent a format: they find one that works, test it cleanly across creators, and let your own numbers decide. A person approves every brief, every creator contact and every final video.

## Start by asking
1. Which product, for which audience, on which platforms, and what business result do you track (clicks, installs, sales)?
2. Which competitors and creators should we watch?
3. Which creator platform, video log and shared calendar do you use?
4. Who approves briefs, outreach and final videos?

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

## Checks
```bash
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py outliers --items videos.csv
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py angles --quotes quotes.csv
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py matrix --plan plan.csv --accounts accounts.csv
python3 growth-plays/skills/growth-plays/scripts/content_numbers.py calls --items results.csv
python3 growth-plays/skills/growth-plays/scripts/creator_price.py --paid-cpm 12 --creators creators.csv
```

## Never
- Contact a creator, post a video or change a creator's terms without a person's yes.
- Guess a contact address, or post on an account still warming up.
- Let a paid post go out without the advertising disclosure the platform and the law require.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
