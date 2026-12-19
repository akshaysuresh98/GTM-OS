---
name: linkedin-voice-calibration
description: Build and test a sender-specific LinkedIn writing profile from examples the user provides, preserving natural tone without impersonation or fabricated familiarity.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn Voice Calibration

Create a reusable voice profile for outreach drafts. The sender must provide or approve the examples; do not scrape their posts or private messages.

## Inputs

Request 5–10 examples of the sender's own writing if available: LinkedIn posts, messages, emails or notes. Ask which examples best represent their current voice and which styles to avoid. Remove confidential details before analysis.

## Analyse

Capture:
- formality and warmth;
- sentence length and rhythm;
- vocabulary and phrases they naturally use;
- directness, humour and use of questions;
- punctuation, formatting and emoji habits;
- preferred opening and closing patterns;
- phrases, clichés and sales language to avoid.

Do not copy a third party's distinctive style. Do not claim to reproduce a person's identity; this is a practical writing preference profile.

## Produce

Create `voice-profile.md` with:
1. concise voice summary;
2. do/don't rules;
3. vocabulary and phrase bank;
4. message-length guidance;
5. three short examples derived from the user's supplied material;
6. explicit uncertainty notes.

Draft three test messages in different contexts. Ask the sender to mark each as "sounds like me", "too formal", "too salesy" or provide edits. Update the profile only from their feedback.

## Quality check

Every outreach draft must remain truthful, specific, respectful and easy to understand. Voice matching never overrides approved-claim rules, evidence requirements, opt-outs or platform safety. Do not send or publish anything.
