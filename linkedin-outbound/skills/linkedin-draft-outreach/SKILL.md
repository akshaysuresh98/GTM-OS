---
name: linkedin-draft-outreach
description: Create sender-voice-aligned LinkedIn connection notes and follow-ups using verified prospect evidence, then lint and prepare a human-review handoff.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.1.0"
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

Adapt to the approved sender voice. Avoid identical template wording across a batch.

## Lint

Check evidence, role relevance, claim approval, natural voice, clarity, length, links, pitch intensity, stock phrases, false familiarity, urgency, opt-outs and duplicate wording. Use the existing `li_queue.py lint` when its schema applies. Return pass/fail and a concrete correction for each failure.

## Output

Create a CSV draft queue with prospect ID, stage, message, signal, source URL/date, personalisation rationale, lint result and reviewer status. Provide a sender handoff checklist.

**Stop before sending.** A human reviews, edits and sends every message manually from their own account. No scraping, automated profile visits, auto-connect or auto-send.
