# Growth Plays

Seven ready growth plays, each on one page with its trigger, who it reaches and who it never reaches, its steps, where a person decides, what to measure and when to stop, plus three checks that propose and hold but never act.

- **Lead magnet loop with commenter tiers:** a weekly LinkedIn giveaway where every commenter is put in a tier by a written fit rule, and the booking link only goes to people who fit.
- **Account pages with the account's own numbers:** one page per top account, with sourced estimates, sent by the owner, with each forward linked to the signal that first brought the account in.
- **Two-person loop:** content warms the target accounts; an account that engages twice is handed to outbound with its context.
- **Video answers for AI search:** one video per buyer question, answered in the first minute, with a weekly check of who AI assistants name.
- **Paid social creative testing:** briefs from customer words, one promise per ad, and a daily verdict per ad.
- **Creator program priced against paid reach:** a fair price per video worked out from the same reach bought as ads.
- **Seasonal sale run:** a guard that holds every budget step, launch or email when blended return, acquisition cost or stock breaks its limit.

The checks:

| Script | What it does |
|---|---|
| `ad_decision.py verdict` | Proposes tag first, wait, scale, iterate or kill per ad, with the number that decided it |
| `ad_decision.py stages` | Counts ads by the buyer's awareness at the first line, flags empty or thin stages and stages sharing one landing page |
| `ad_decision.py guard` | Exit 1 when a sale push breaks its return, acquisition cost or stock limit; the push waits for the owner |
| `creator_price.py` | Fair price per creator video against paid reach; exit 1 when an offer is over 1.5 times fair |
| `ad_decision.py funnel` | Names the first step where each ad's funnel breaks against the median: creative, page load, page or checkout |
| `ad_decision.py memo` | The three most expensive leaks in the period, largest first |
| `ad_decision.py fading` | Exit 1 when an angle's cost keeps rising or its click rate falls as frequency climbs |
| `ad_decision.py pages` | Exit 1 when a landing page's type or length doesn't fit how aware its visitors are |
| `ad_launch_check.py` | Exit 1 when a launch plan has a missing bet, mixed formats, wrong sizes, add-ons on, no tracking, bad names, a past start time or floors that crowd the budget |
| `content_numbers.py` | Short video: outliers against each account's usual, scale/keep/cut calls by thirds, buyer-quote angles that need two sources, and a posting plan check |
| `own_history.py` | Rates this campaign or week against your own past results in thirds; exit 1 when replies, positive replies or calls are bad |
| `seo_checks.py` | Search and AI-search numbers: pages losing clicks and why, top-ten pages under your own click rate, your pages competing for one query, keyword groups, title problems, which AI crawlers robots.txt lets in |
| `ecom_numbers.py` | Clean revenue, margin after ads, spend tiers held for seven days, concentration, a free-shipping threshold, revenue per visitor for one-change tests, and the bar for shop affiliates |

> Please read the [Disclaimer](#disclaimer) before using this with real data.

## Try it in two minutes

Python 3, standard library only, no network access.

```bash
bash growth-plays/examples/run-example.sh
```

## Use it

Read the play in [skills/growth-plays/references/plays.md](skills/growth-plays/references/plays.md), fill its one-page shape, then run the checks on your own exports (each script's `--help` lists its columns). Results go on the [campaign-dashboard](../campaign-dashboard/) by `play_id`; scheduled runs go in an [agent-teams](../agent-teams/) job list. Or install the skill and ask your agent: *"Which of our ads should we kill or scale?"* See [skills/README.md](skills/README.md).

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example data is made up. The scripts never change a budget, pause or launch an ad, post or message anyone; a person approves every such step. Follow each platform's rules and advertising disclosure law where you operate. Not legal advice. Not affiliated with or endorsed by any tool or ad platform.
