---
name: linkedin-draft-outreach
description: "Use when qualified LinkedIn prospects need a connection note, a first message after they accept, or follow-ups written from sourced evidence in the sender's own voice, then checked and handed over for a person to send. It writes; to rank the list first use linkedin-lead-filter, to answer replies use linkedin-sdr-reply-handler, and for cold email use outbound-writing-desk."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# LinkedIn Draft Outreach

Draft individual messages for qualified prospects. Read the SDR brief, company brain, voice profile and lead evidence before writing.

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

## Lint

Check evidence, role relevance, claim approval, natural voice, clarity, length, links, pitch intensity, stock phrases, false familiarity, urgency, opt-outs and duplicate wording. Return pass/fail and a concrete correction for each failure.

```bash
python3 scripts/li_queue.py lint examples/drafts.csv        # exit 2: two sample drafts pass, two fail on purpose
```

The columns are `person_id, kind, text, source_used`, with `kind` set to `note` or `message`.

## Output

Create a CSV draft queue with prospect ID, stage, message, signal, source URL/date, personalisation rationale, lint result and reviewer status. Provide a sender handoff checklist.

**Stop before sending.** A human reviews, edits and sends every message manually from their own account. No scraping, automated profile visits, auto-connect or auto-send.
