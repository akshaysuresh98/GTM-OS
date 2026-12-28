---
name: linkedin-draft-outreach
description: "Use when qualified LinkedIn prospects need a connection note, a first message after they accept, or follow-ups written from sourced evidence in the sender's own voice, then checked and handed over for a person to send. It writes; to rank the list first use linkedin-lead-filter, to answer replies use linkedin-sdr-reply-handler, and for cold email use outbound-writing-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.4.0"
  part-of: gtm-os
---

# LinkedIn Draft Outreach

Draft individual messages for qualified prospects. Read the SDR brief, company brain, voice profile and lead evidence before writing.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Who is sending, and where is their voice profile, or a few messages they wrote themselves?
2. What do you sell, to whom, and which claims and proof are approved?
3. Which people is this for, what evidence is there for each (link and date), and which message is next: a connection note, a first message or a follow-up?
4. Who reviews the drafts, and who must not be contacted?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

## Pre-draft checks

For every prospect confirm:
- correct person, company and current role;
- relevant source URL and event date;
- factual reason this person is relevant;
- approved claims and proof only;
- sender has a truthful basis for first-person statements;
- no opt-out, exclusion or cooldown conflict.

If any check fails, hold the record or use a neutral draft that does not pretend to be personalised. Never invent familiarity, referrals, conversations, shared interests or pain.

## Message sequence

1. **Connection note:** concise, contextual, human; no hard pitch, link or unsupported claim.
2. **Follow-up 1:** only after acceptance or a relevant interaction; add a useful observation, question or resource that fits the person's role.
3. **Follow-up 2:** respectful close-the-loop note; no pressure, false urgency or guilt.
4. **Reply-specific response:** use the reply handler when a response arrives; do not blindly continue a prewritten sequence.

Good and bad examples of each, with the reasons, are in `references/messages.md`. Keep a connection note under 200 characters: that is the limit on a free account, and free accounts can add a note to only a few invites a month, so check the sender's account and save notes for the best-ranked people.

Adapt to the approved sender voice. Avoid identical template wording across a batch.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.
`li_queue.py queue` and `li_queue.py handoff` make the same check and won't run without `--never`.

## Lint

Check evidence, role relevance, claim approval, natural voice, clarity, length, links, pitch intensity, stock phrases, false familiarity, urgency, opt-outs and duplicate wording. Return pass/fail and a concrete correction for each failure.

```bash
python3 scripts/li_queue.py lint examples/drafts.csv        # exit 2: two sample drafts pass, two fail on purpose
```

The columns are `person_id, kind, text, source_used`, with `kind` set to `note` or `message`.

## Output

Create a CSV draft queue with prospect ID, stage, message, signal, source URL/date, personalisation rationale, lint result and reviewer status. Provide a sender handoff checklist.

**Stop before sending.** A human reviews, edits and sends every message manually from their own account. No scraping, automated profile visits, auto-connect or auto-send.
