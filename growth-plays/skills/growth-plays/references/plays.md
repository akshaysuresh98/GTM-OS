# Seven growth plays

Each play follows the same one-page shape: when to pick it, what starts it, who it reaches and who it never reaches, the steps, where a person decides, what to measure, the guardrails and when to stop. Give every play a `play_id` and keep it on every record it touches, so its results can be read apart from everything else (see [campaign-dashboard](../../../../campaign-dashboard/)). Build every play on a shared [company-brain](../../../../company-brain/).

## 1. Lead magnet loop with commenter tiers (`play_id` GP1)
- **Pick it when** the founder or team posts on LinkedIn and wants conversations, not only reach.
- **Starts with** one post a week that gives something away (a template, a checklist, a teardown) to anyone who comments one keyword.
- **Reaches** everyone who comments the keyword. Never competitors, customers already in a sales thread, people who opted out, or anyone outside the regions you can sell to.
- **Steps:** choose the idea from what worked last week; write ten openings in the buyer's words and keep the three that read well on a phone; write the post and build the resource; remove stock AI phrasing and any claim without a source; publish after approval. Then put every commenter in a tier with a written fit rule: tier 1 is a decision-maker at an ICP company (talk first), tier 2 is anyone else at an ICP company (resource and up to two follow-ups), tier 3 is everyone else (resource only). Send the resource by DM, and pass tier 1 replies to the reply team.
- **A person** signs off the post, the giveaway and each DM. The booking link goes only to people who fit.
- **Measure** comments per post, the share in tier 1, DM reply rate, and meetings per post against weeks with no giveaway.
- **Guardrails:** no automated comments or connection requests outside the platform's rules; opt-outs and contact limits apply.
- **Stop when** after six posts tier 1 is under 10% of commenters or none of them booked a meeting. Change the topic or the resource first.

## 2. Account pages with the account's own numbers (`play_id` GP2)
- **Pick it when** a one-page site per top account would carry the case better than a deck.
- **Starts with** an account picked this week from intent and signals.
- **Reaches** top-tier accounts with a known buying group. Not late-stage open deals unless the owner asks, and not accounts whose data can't support an estimate.
- **Steps:** brief the account (buying group, their own phrasing from calls and messages, the most similar won and lost deals); draft one page with their goals, how you help, the closest customer story and a calculator filled with their own numbers, each number sourced and marked as an estimate; a person approves; the owner sends it to the champion; log opens and forwards per person and trace meetings back to the signal that started them.
- **A person** (the account owner) approves and sends every page.
- **Measure** pages opened and forwarded, new people in the buying group reached, meetings and pipeline against a held-back group of top accounts that got the usual brief.
- **Guardrails:** no tracking the company's privacy notice doesn't cover.
- **Stop when** pages aren't forwarded inside the account after ten sends; go back to the brief.

## 3. Two-person loop: content warms, outbound converts (`play_id` GP3)
- **Pick it when** one or two people run both content and outbound.
- **Starts with** a daily signal check on the target accounts and a monthly content plan for the same accounts.
- **Reaches** one shared account list from the CRM (or a sheet). Customers and open deals stay out of cold outreach.
- **Steps:** score each account on fit and intent, 0 to 5 each, and rank by the product of the two. Accounts at or above the bar (for example 15) are enriched (blanks stay blank) and get a short sequence that opens on the signal, under about 75 words with one question. The rest go to the content side, which posts and comments around those accounts. An account that engages twice is handed to outbound as a warm signal with its context. Score for a week with no sends first, and start sequences only when the scores match the team's judgment.
- **A person** approves every message and post.
- **Measure** warm hand-offs per month, reply rate warm against cold, meetings per 100 accounts.
- **Guardrails:** one owner per account; one contact limit across both sides.
- **Stop when** warm hand-offs reply no better than cold after two months; run the two as separate plays.

## 4. Video answers for AI search (`play_id` GP4)
- **Pick it when** AI assistants cite videos for your buyers' questions and you can film.
- **Starts with** a question list built once, one video per top question, and a weekly citation check.
- **Reaches** buyer questions from calls, tickets, search terms and forums, each with its source (unsourced ones marked as guesses). Drop questions the product can't answer honestly.
- **Steps:** one video per question: the title is the question, a one-sentence answer in the first minute, four to six parts. Script only claims the company supplied. Fix the auto-captions (product and people names), add chapters and a plain description with page links. List channels already cited for competitors and draft short pitches for a person to send. Each week, ask each assistant every question three times in a fresh chat and log who is named ([signal-engine](../../../../signal-engine/)'s `answer_share.py`).
- **A person** approves the plan before filming, publishes and sends pitches.
- **Measure** share of answers that name you per question and assistant, week on week.
- **Guardrails:** follow the assistants' terms on automated use; no invented claims.
- **Stop when** after eight weeks no video is cited and the share hasn't moved; put the effort into written answers and outside sources.

## 5. Paid social creative testing loop (`play_id` GP5)
- **Pick it when** you spend on paid social and new ads are chosen by taste.
- **Starts** weekly, and when an ad reaches its decision point.
- **Reaches** your own ad account; competitors' ads only from public ad libraries.
- **Steps:** list competitors' live ads and keep the ones running longest and copied most (a sign of scale, not proof of profit); break each into opening, format, angle and offer; check each idea against your test log and skip angles that already lost unless there is a reason to retest; write briefs in customers' words (a hypothesis, who it's for, the idea, three to five openings) keeping each ad to a single promise; rate every brief on the same fixed scorecard. Launch a single angle in each ad set, moving and still formats kept in separate sets, a written bet on every ad. Each morning `ad_decision.py verdict` proposes kill, iterate, scale or wait per ad with the number that decided it; a person approves every change and each verdict adds one line to the learning log. Tag each ad with the buyer's awareness at its first line and run `ad_decision.py stages`; brief the empty stage first, and give each stage its own landing page.
- **A person** approves briefs, copy, launches and every pause or budget change.
- **Measure** cost per result against target, share of briefs that become winners, learnings per batch.
- **Guardrails:** no budget change without a yes; spend floors and caps written down once.
- **Stop when** a month of tests finds no winner; go back to customer research (reviews, calls, tickets) instead of more versions of the same angles.

## 6. Creator program priced against paid reach (`play_id` GP6)
- **Pick it when** creators already make content your buyers watch.
- **Starts with** monthly scouting, and a brief when a format works.
- **Reaches** small niche creators (often 5k to 50k followers) already making the format, starting with those your customers follow. Not anyone promoting a competitor at the same time.
- **Steps:** find short videos that work in the category and break each down (opening, product moment, payoff); collect openings from reviews, comments, tickets and forums; write a one-line brief that lets the creator use the product their own way; price each deal against buying the same reach as ads with `creator_price.py` (half the paid CPM by default, their average views over the last ten videos, less the share of their audience you can't sell to); require a public post, a campaign tag, a clear early disclosure and no competing brand; keep a posting calendar and check for late deliveries.
- **A person** approves every brief and does the creator outreach.
- **Measure** cost per thousand views against paid, and branded and marketplace search in the weeks after posts, not only codes or links.
- **Guardrails:** advertising disclosure rules where the creator posts; written terms per creator.
- **Stop when** creator CPM stays above paid CPM after two rounds; move the budget back to paid tests.

## 7. Seasonal sale run (`play_id` GP7)
- **Pick it when** a big sale period is coming and spend, offers and stock will move fast.
- **Starts with** a plan four to six weeks before, a daily check during the sale and a wrap-up the day after.
- **Reaches** your own customers first with the best offer; prospecting keeps most of its budget (about 70%) on evergreen ads.
- **Steps:** keep sale ads apart from evergreen ones; on day one launch last season's winners and the best evergreen ads with the sale banner; move ads that pick up into their own ad set; raise budget in small steps, starting early; word the offer, guarantee and stock limit the same on the site, in ads and in support. Before every budget step, launch or email, run `ad_decision.py guard` on blended return on spend, blended acquisition cost and stock; any fail holds the push until the owner says yes. The day after, find every ad still naming the sale and move prospecting to the next offer.
- **A person** (the owner) approves every budget step, launch and send.
- **Measure** blended return on spend, new customers and what each cost, stock-outs, against last season.
- **Guardrails:** no discount claim the site doesn't honour; email consent and suppression lists apply.
- **Stop when** the guard fails twice in a row; pause new pushes until the owner reviews the plan.
