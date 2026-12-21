# Agent team shapes

Nine ready-made shapes for a team of agents that one company shares. Each is a chain of roles: what starts the role, what it reads, what it passes on and the point where a person has to say yes. Set up one team at a time, in this order: the shared brain, then the plays the team runs, then the schedule and its gates, then the numbers.

## Rules for every team
- **One brain for all roles.** Every role reads the same [company-brain](../../../../company-brain/) folder. Nothing about the company is pasted into a role's own prompt, so a correction fixes every role at once.
- **Every hand-off is written down.** The `after` column in the job list says which job feeds which, so the morning report can show when a role ran on bad input.
- **Agents propose, people decide.** Nothing reaches a buyer, a public post, the CRM or an ad budget until a named person approves it.
- **Ten records by hand first.** Run each role on about ten real records and check the output before it runs on a schedule.
- **Judgment goes in a file.** When a role decides something (is this account a fit, is this ad a winner, is this detail real), write the rule as a scorecard or rule set the team can read and change, not as a feeling in a prompt.

## 1. Chief of staff (first job every working day)
Reads the brain's feed, the open deals and yesterday's run report (`schedule_check.py report`). Posts a brief of no more than 8 lines: today's meetings, what changed overnight, open actions and who owns them, risks, and what waits for approval. Once a week it sums up what shipped, what moved and what is stuck, and lists facts it isn't sure of for a person to confirm. It flags; it never acts for another role.

## 2. Outbound signal team
Signal finder (weekday mornings; a signal without a link and a date doesn't count) → qualifier (a written fit score; only accounts over the bar go on) → contact finder (several sources checked against each other; a blank stays blank, an address is never guessed) → researcher (one true detail per person, with its source; no detail, no message) → first message (opens on the signal, short, one question, no meeting ask in the first email) → follow-ups (a new reason each time; any reply stops them) → reply handling. Built in [signal-engine](../../../../signal-engine/).

## 3. LinkedIn content team
Idea finder (what worked in the niche last week) → hook writer (ten openings in the buyer's words; a person picks one) → writer (in the founder's voice file, rotating stories, how-tos, opinions and customer cases) → editor (removes stock AI phrasing and any claim without a source) → image brief (only after the words are approved) → comment handling (see the lead magnet loop in [growth-plays](../../../../growth-plays/)). Voice work lives in [linkedin-outbound](../../../../linkedin-outbound/).

## 4. Inbox and reply team
Watches replies in working hours → sorts each one (interested, question, objection, later, referral, not interested, unsubscribe, out of office) → rereads the whole thread and the person's profile → drafts one short answer to what they actually asked, with no pitch → checks the person fits before a call is offered → drafts a fresh follow-up for quiet threads each morning. Every draft waits for a person. An unsubscribe stops every channel the same day.

## 5. Account-based team
Intent finder (which top-tier accounts are showing buying intent right now, each with its signal and source) → brief writer (the buying group, their own words, the closest won and lost deals) → account page builder (the account's goals, how you help, a calculator with their numbers) → engagement tracker (who opened and forwarded; which meetings came from which signal).

## 6. Sales assistant and pipeline team
After each call: update the deal, record any decision with its reason and the call link, add one line to the feed, quote the buyer exactly, and draft the follow-up and proposal the same day. A discount over the limit goes to the approver, and a refusal keeps the price and says why. Mondays: deals with no contact for 7 days, late next steps and their owners, and which deals look closest to signing this month (read only). Fridays: follow-up drafts for quiet deals, for their owners to send. A new deal owner gets a catch-up where every fact names its source. Deal checks live in [deal-desk](../../../../deal-desk/).

## 7. Paid social team
Ad researcher (competitors' longest-running and most-copied ads) → landing page check (is the problem the ad or the page) → angle finder (reviews, comments, support tickets, forums, calls) → brief writer (checks the test log first; one promise per ad; a fixed scorecard) → creative maker (copy waits for approval) → launcher (one angle per ad set; nothing goes live without a yes) → daily verdict (`ad_decision.py verdict` in [growth-plays](../../../../growth-plays/); every pause or budget change is asked first) → learning log (one line per verdict).

## 8. Creator team
Format finder (short videos that work in the category, from small accounts) → breakdown (opening, product moment, payoff) → brief writer (the brief waits for approval) → creator finder (small niche creators already making the format; a person does the outreach) → price check (`creator_price.py` in [growth-plays](../../../../growth-plays/)) → posting calendar with a daily check for late deliveries.

## 9. Two-person team
One GTM engineer runs signals, scoring, enrichment and sequences; one content engineer warms the same accounts with posts and comments and hands back any account that engages twice. See [growth-plays](../../../../growth-plays/).
