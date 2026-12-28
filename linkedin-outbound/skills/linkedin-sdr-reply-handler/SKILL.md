---
name: linkedin-sdr-reply-handler
description: "Use when someone pastes or exports LinkedIn replies and wants each one classified, opt-outs and buying questions caught, the next step chosen and an answer drafted for a person to send. For a whole inbox worked by several agents with tiers and booking use linkedin-inbox-team; to write the outreach itself use linkedin-draft-outreach."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.4.0"
  part-of: gtm-os
---

# LinkedIn SDR Reply Handler

Triage reply text supplied by the user or an authorised export. Do not log into LinkedIn, scrape inboxes or send replies.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Which replies (paste them or name the file), and what was said before each one?
2. What may an answer say on price, features, dates and customers, and is there a booking link?
3. Who fits for a call, and who decides on the unclear ones?
4. Where are opt-outs recorded, and who sends the answers?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## Classify

Choose one primary category and confidence:
- positive interest;
- question / needs information;
- referral;
- not now / timing;
- objection;
- neutral acknowledgement;
- not interested;
- explicit opt-out;
- ambiguous / human judgement required.

## Recommended handling

- **Positive interest:** draft a helpful response; propose a meeting only when context supports it.
- **Question:** answer from approved product facts; flag missing information rather than guessing.
- **Referral:** thank the sender; do not assume the referred person has consented to contact.
- **Not now:** ask whether a later follow-up is welcome only when appropriate; otherwise close respectfully.
- **Objection:** acknowledge it and respond only with approved evidence.
- **Not interested:** close and suppress further promotional outreach.
- **Opt-out:** immediately mark do-not-contact; do not draft another promotional message.
- **Ambiguous:** route to a human.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.
An opt-out in a reply goes on that list the same day, with the reason and the date, before anything else is drafted.

## What the answer sounds like

Answer what they said in the first sentence. One to three sentences, their tone, one question at most.

| They wrote | Category | Draft |
|---|---|---|
| "Sounds useful, how does it handle scans?" | question, leaning positive | "It reads scans, and flags the pages it isn't sure about. Are most of yours scanned?" |
| "We have a spreadsheet for that." | objection | "That works until a contract never makes it onto the sheet. Has that happened to you yet?" |
| "Try me in the new year." | not now | "Will do. Is February better than January?" |
| "Talk to Ana, she runs this." | referral | "Thank you. May I tell her you pointed me her way?" |
| "Not for us." | not interested | "Thanks for telling me. All the best with the new plants." |
| "Please stop messaging me." | explicit opt-out | no more drafts; suppressed on every channel today |
| a thumbs-up and nothing else | ambiguous | a person decides |
| "Is this a bot?" | question | the truth: "An assistant helps me draft, and I read and send every message." Only if that is so |

Two categories fit: choose the more careful one, and say what the other would have been. The rest of the thread isn't there: ask for it before drafting.

## Output

Return prospect ID, category, confidence, rationale, opt-out flag, next action, response draft, unresolved facts and any proposed CRM update. CRM writes remain proposals until separately approved.

## Guardrails

Never override an opt-out. Do not schedule or send follow-ups. Do not infer intent beyond supplied text. Keep a human responsible for final interpretation and response.
