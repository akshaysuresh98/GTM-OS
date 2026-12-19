---
name: linkedin-sdr-reply-handler
description: Classify supplied LinkedIn replies, detect opt-outs and buying questions, recommend next actions and draft human-reviewed responses.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.1.0"
  part-of: gtm-os
---

# LinkedIn SDR Reply Handler

Triage reply text supplied by the user or an authorised export. Do not log into LinkedIn, scrape inboxes or send replies.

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

## Output

Return prospect ID, category, confidence, rationale, opt-out flag, next action, response draft, unresolved facts and any proposed CRM update. CRM writes remain proposals until separately approved.

## Guardrails

Never override an opt-out. Do not schedule or send follow-ups. Do not infer intent beyond supplied text. Keep a human responsible for final interpretation and response.
