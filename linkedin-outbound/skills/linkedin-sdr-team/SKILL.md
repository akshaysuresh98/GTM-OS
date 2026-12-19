---
name: linkedin-sdr-team
description: Orchestrate a human-supervised LinkedIn SDR workflow from business onboarding and voice calibration through lead scoring, personalised outreach drafts, reply handling and campaign retrospectives. Use when building or operating a complete LinkedIn outbound motion.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn SDR Team

Run a complete, modular LinkedIn SDR operation. Coordinate six specialist skills: onboarding, voice calibration, lead filtering, outreach drafting, reply handling and campaign retrospectives.

## Operating sequence

1. **Onboard** — establish the offer, ICP, exclusions, target outcomes, evidence standards and approval rules. Do not process a prospect list until the operating brief is complete.
2. **Calibrate voice** — learn the sender's natural writing patterns from examples they provide. Produce a voice profile and test drafts for approval.
3. **Filter leads** — clean and qualify a user-provided or lawfully obtained lead list. Score only against documented ICP fit and observable, sourced buying signals.
4. **Draft outreach** — prepare individual connection notes and follow-ups. Every personalised claim must have a source. Keep first touches relevant, concise and non-deceptive.
5. **Handle replies** — classify replies, recommend next steps and draft responses. Stop on opt-out, disinterest or uncertainty.
6. **Run a campaign retro** — analyse supplied campaign data, identify the weakest stage and recommend one controlled improvement.

## Shared rules

- Read the GTM-OS `company-brain` context when available: ICP, personas, buyer language, approved claims, proof, exclusions and operating rules.
- Reuse the existing `linkedin-outbound` queue, linter, tracker and handoff tools where appropriate. Do not create a parallel system without a reason.
- Keep a traceable record of source, observation date, fit rationale, score, draft status, approval and outcome.
- Separate facts, hypotheses and unknowns. Never invent prospect activity, familiarity, intent, results or customer proof.
- Use minimum necessary prospect data. Respect deletion requests and applicable privacy requirements.
- A human reviews and sends every LinkedIn invite, message, InMail or comment. No scraping, automated profile visits, auto-connect, auto-send, account rotation or evasion of platform limits.
- Never write to a CRM, trigger a live integration or enable a scheduled workflow without explicit approval for that action.
- If the user asks for a task that crosses an approval gate, prepare the work and stop with a clear approval request.

## Deliverables

A completed run should leave: an approved operating brief, voice profile, scored lead list with evidence, reviewed draft queue, reply disposition log and campaign retro. Use the specialist skills independently when only one stage is needed.

## Specialist skills

- `linkedin-sdr-onboard`
- `linkedin-voice-calibration`
- `linkedin-lead-filter`
- `linkedin-draft-outreach`
- `linkedin-reply-handler`
- `linkedin-campaign-retro`

## Quick start

Ask: "Onboard this LinkedIn SDR play for [offer] and [ICP]. Use the company brain if present. Do not send anything."
