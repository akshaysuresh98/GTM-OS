---
name: linkedin-voice-calibration
description: "Use when drafts don't sound like the sender, or before the first LinkedIn message is written for someone: builds a reusable voice profile from writing they supply, tests it on three short messages and corrects it from their feedback. To write the campaign's messages afterwards use linkedin-draft-outreach; for a company's brand voice use company-brain."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# LinkedIn Voice Calibration

Create a reusable voice profile for outreach drafts. The sender must provide or approve the examples; do not scrape their posts or private messages.

## Start by asking
**Ask first, then stop.** Send all 3 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. Whose voice is it, and can you paste 5 to 10 things they wrote themselves (LinkedIn posts, messages, emails or notes)?
2. Which of those sound most like them today, and which styles should be avoided?
3. What will the voice be used for, and who says when a draft sounds right?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

Remove confidential details before analysis.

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

`examples/voice-profile.md` shows a finished profile after one round of feedback.

**With fewer than five examples:** say so, write the profile with what there is, and mark which lines rest on a single message. **With none:** don't invent a voice. Use plain, short defaults and calibrate on the first three drafts the sender corrects.

## Quality check

Every outreach draft must remain truthful, specific, respectful and easy to understand. Voice matching never overrides approved-claim rules, evidence requirements, opt-outs or platform safety. Do not send or publish anything.
