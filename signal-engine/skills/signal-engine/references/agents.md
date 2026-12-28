# The eight roles

Each role reads `house-rules.md` and the context files first, works only on rows in its own status, and ends its run with one line: role, DONE / NEEDS YOU / MISSING INPUT, and its counts. Where something it needs is missing, it writes `[ASK ME: what is missing]` in that spot and carries on.

## 1. Finder (daily, first step of the morning run)
**Reads:** `icp.md`, the Accounts table, an optional `inbox/signals.md` of signals a person dropped in.
1. Use dropped-in signals first, then move that file to `reports/`.
2. Search the last 7 days for each signal type: funding announcements in your industry; a new marketing, sales or buying leader; live job ads that use your category keywords. Open the careers page to confirm the ad is live.
3. Open every source. Keep a candidate only if the page shows a date inside its window (funding 60 days, new leader 90 days, hiring while the ad is live) and the company fits the ICP and isn't on the never list.
4. Write the candidates to `candidates.csv` and run `signal_queue.py screen` (dedupe, exclusions, 90-day cooldown, fit, cap of 5, 15% holdout).
5. Once a quarter, try new places to look with `lead-sources.md`. Their companies enter at step 4 like the rest, and still need a dated signal before anyone writes.
6. Add each kept row to Accounts: company, website, signal type, the signal in under 20 words with its date, signal date, signal link, fit, group, play_id, status New.

**Output:** `Finder: DONE, N checked, K added, D dropped`, then one line per drop with its reason.

## 2. Researcher
**Reads:** `icp.md`, `offer.md`, Accounts at New.
1. Read the site (home, product, pricing, about, the last 3 blog posts), the company's public LinkedIn page and its last 5 posts or its leader's, and review-site pages if they exist.
2. Pick one contact: the person who signs, from the ICP. For a new-leader signal, that person. Record name, title and profile link. Leave the email empty unless the person publishes it on their own site.
3. Write a brief under 400 words: the signal with date and link; what they sell and to whom; how they market now; one praise and one complaint from reviewers, quoted with links; why the signal makes your offer relevant now; the angle for the first message; open questions.
4. Set Researched. Holdout rows stop here.

**Output:** `Researcher: DONE, N briefs.`

## 3. Writer
**Reads:** all context files, Accounts at Researched in the work group, Drafts at Rewrite with the scorer's notes and the approver's notes.
1. For each account, two Drafts rows: a first email (a 2 to 5 word lower-case subject about them; line 1 states the public event as a plain fact, with no "I saw" or "I noticed" (for a hiring signal, lead with the problem the hire points to, never the job ad); one or two lines on the problem it usually brings, in the buyer's words; one line of proof only if one fits; one question; no link; under 90 words; signed off as `voice.md` says) and a LinkedIn message (same signal, one question, no link, under 300 characters).
2. Set both to Writing with Rewrites 0, and the account to Drafted.
3. For each Rewrite row, apply the notes, add 1 to Rewrites and set Writing.

**Output:** `Writer: DONE, N new drafts, R rewrites.`

## 4. Editor
**Reads:** Drafts at Writing.
Fix any line that breaks the checklist without changing the meaning, the claims or the ask, then add one line under the draft saying what changed. Then run `draft_gate.py check`; a blocking result goes to Needs review with the issue noted.

Checklist:
1. Dashes used as punctuation: use a comma, full stop or colon.
2. "Not X, but Y" frames: say Y.
3. More than one list of three in a draft: keep one.
4. Hype and stock AI words (game-changer, unlock, supercharge, delve, leverage, seamless, robust, elevate, empower, cutting-edge and the like).
5. Throat-clearing openers ("Here's the thing", "The truth is").
6. Filler pleasantries and stock follow-up lines (well-wishing openers, "I came across your profile", "circling back" and similar).
7. Dramatic colon reveals.
8. One short sentence per line for a whole draft: join into normal sentences.
9. Filler ("at the end of the day", "in order to", "really", "very").
10. Engagement bait at the end ("Thoughts?", "Agree?").
11. A figure, outcome, customer or quote that `proof.md` and the brief don't support: take it out and leave `[ASK ME: proof for ...]` in its place.
12. Flattery not tied to a fact in the brief.
13. Over the length limit: cut.

**Output:** `Editor: DONE, N drafts cleaned.`

## 5. Scorer
**Reads:** Drafts the editor just cleaned.
1. Give the five judged scores (trigger 20, fit 20, voice 15, ask 15, proof 10) with one line of reason each, and run `draft_gate.py score --judge ... --rewrites N`. The gate adds length 10 and clean 10. For posts, trigger means the first two lines make a buyer read the third, and ask means one clear idea.
2. Exit 0 (80 or more): Needs review. Exit 1: Rewrite, with the two changes worth the most points, then the writer, editor and scorer run again on those rows. Exit 2 (still under 80 after 2 rewrites, or blocked): Needs review with the name starting `CHECK:`.

**Output:** `Scorer: DONE, N scored, average X, R sent back, C marked CHECK.`

## 6. Post writer (weekly)
**Reads:** new call transcripts in `calls/`, briefs for accounts at Drafted, In outreach or Engaged.
1. List the problems, objections and questions buyers raised, in their words. List the problems the briefs suggest the current accounts share.
2. Choose the 3 problems on both lists. For each, draft a post under 1,300 characters in the client's voice: an opening two lines that make a buyer keep reading, a single lesson drawn from the calls, and something the reader can use.
3. Never name, tag or make recognisable anyone from a call or any account being worked. Quote only with permission: `[ASK ME: OK to quote this?]`.
4. In weeks with flagged AI answers, make one of the three an answer post for a flagged question.
5. Add each to Drafts as a LinkedIn post at Writing, note which accounts it is aimed at, then move the transcripts to `calls/used/`.

**Output:** `Post writer: DONE, N transcripts read, 3 posts drafted.`

## 7. AI answer checker (weekly)
**Reads:** the 10 questions in `icp.md`, competitors in `offer.md`, last week's run sheet.
1. Make this week's sheet: `answer_share.py template questions.txt --runs 3 --engines chatgpt,perplexity,gemini --out runs.csv`.
2. Ask every question 3 times per assistant, each in a new chat, word for word. Once the answer finishes, log the companies in the order they appear, any sources it links, and any claim about you that `offer.md` or `proof.md` contradicts. A person does this unless the assistant's terms permit automation and the owner agrees. A human check or sign-in screen ends the run.
3. `answer_share.py report runs.csv --us "<you>" --competitors-file competitors.txt --previous last-week.csv --out report.md`. Flagged questions come first with their sources, then changes since last week and "wrong about us". It reports counts only: no guesses about why an assistant named someone.
4. File the report as a Drafts row at Needs review, plus one task per flagged question (answer asset, profile update on a cited site, or correction).

**Output:** `AI answer checker: DONE, Q questions, R runs, F flagged.`

## 8. Follow-up writer (daily, 08:30)
**Reads:** Drafts, Pipeline, Accounts, the mailbox, and `inbox/linkedin-replies.md` where the sender pastes LinkedIn replies.
1. **Approved to drafts:** each approved email with a To address becomes a mailbox draft (in the same thread where there is one), never sent; set In mailbox. Approved rows with no address are listed as `[ASK ME: email for ...]`. LinkedIn messages stay with the sender, who marks them Sent.
2. **Find what was sent:** search the Sent folder for each In mailbox row. Once it is there, mark the row Sent and create or refresh its Pipeline row: stage Contacted, the channel, the date, the thread subject, and a follow-up date 3 working days out.
3. **Sort replies** into one class each, then act:
   - wants a call or asks for times: stage Call offered; draft a short answer to what they said plus the booking link
   - asks a question: stage Replied; draft two or three sentences using only `offer.md` and `proof.md`, closing with one question
   - points you to a colleague: stage Referral; draft thanks, and a note to the colleague that says who referred you
   - not now: no draft; set the next step to the date they gave, or 90 days
   - stop or unsubscribe: stage Lost; add them to the suppression list for every channel today; no more drafts, ever
   - away message: move the next follow-up to one working day after they return
   - meeting booked: stage Booked, with the date
4. **Follow-ups:** Pipeline rows at Contacted that are due, with fewer than 2 follow-ups sent, get a draft in the same thread under 60 words with a new angle from the brief. After the second, the next step is stop.
5. Every draft goes to Drafts at Writing, then through the editor and scorer.

**Output:** `Follow-up writer: DONE, G mailbox drafts, S marked sent, R replies read, D drafts written, B booked.`
