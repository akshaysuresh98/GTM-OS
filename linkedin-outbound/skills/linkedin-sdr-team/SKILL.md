---
name: linkedin-sdr-team
description: "Orchestrate a full LinkedIn SDR operating system: onboarding, voice calibration, lead intake, 31-type buying-signal research, lead scoring, personalised outreach, reply handling and campaign optimisation. Use when setting up or running a complete LinkedIn outbound motion. It needs the other linkedin- skills of the same module installed beside it. For a lighter daily queue use linkedin-outbound."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.2.0"
  part-of: gtm-os
---

# LinkedIn SDR Team

Run a complete, modular LinkedIn SDR operation. This is the orchestrator; specialist skills can also be used independently.

## Ask first

**The opening questions come first.** Start with `linkedin-sdr-onboard`: send its ten questions in one message, end your turn and wait. Nothing below starts until its `ask_first.py` exits 0. Never answer one yourself; what the company brain says goes beside the question for the person to confirm. Each specialist skill then asks its own few questions when its step starts.

## End-to-end operating sequence

1. **Onboard the business.** Read the GTM-OS `company-brain` context if there is one. From the person's answers, establish offer, ICP, personas, exclusions, approved proof, campaign goal, data-source policy and approval owners. Save the brief from `templates/sdr-brief.md`.
2. **Calibrate the sender's voice.** Use `linkedin-voice-calibration` with writing examples the sender supplies or approves. Save the resulting voice profile and get feedback on test drafts.
3. **Import and clean leads.** Use `linkedin-lead-filter` and the existing `linkedin-outbound` schemas/tools. Normalise fields, deduplicate, suppress opt-outs and exclusions, and separate account fit from person fit.
4. **Research buying signals.** Apply the 31-type taxonomy in `references/buying-signals.md`. Capture source URL, event date, confidence and evidence summary for each signal. Never convert a weak inference into a factual personalisation line.
5. **Score and prioritise.** When Signal Engine is the source, use `signal-engine/skills/signal-engine/scripts/export_linkedin.py` to hand off account-level evidence. Keep its holdout output separate and never outreach to those accounts. Verify each imported event, classify any unmapped type, and assign evidence confidence manually before using `scripts/signal_score.py`. Then score company fit, persona fit and buying signals separately. Do not combine dimensions into a single score until campaign-specific weights are approved.
6. **Draft outreach.** Use `linkedin-draft-outreach` and the approved voice profile. Prepare a connection note and context-appropriate follow-ups, each tied to verified evidence and approved claims. Run the existing linter and record its results.
7. **Human review and send.** Create a handoff queue. A person reviews, edits and sends each message manually from their own LinkedIn account. The agent does not log in, scrape, visit profiles or send.
8. **Handle replies.** Use `linkedin-sdr-reply-handler` to classify supplied replies, draft responses and immediately mark opt-outs / disinterest as suppressed.
9. **Measure and improve.** Use `linkedin-campaign-retro` to validate funnel definitions, analyse outcomes, identify the earliest bottleneck and propose one controlled experiment.

## Specialist skills

- `linkedin-sdr-onboard` — campaign and business onboarding.
- `linkedin-voice-calibration` — sender voice profile and draft calibration.
- `linkedin-lead-filter` — CSV hygiene, exclusions, ICP qualification and prioritisation.
- `linkedin-draft-outreach` — sourced message drafting and pre-send lint.
- `linkedin-sdr-reply-handler` — reply classification, opt-out handling and response drafts.
- `linkedin-campaign-retro` — funnel diagnosis and campaign experiments.
- `linkedin-outbound` — existing queue, linter, tracker and handoff workflow.

## Before anyone is written to
Read `references/compliance-and-safety.md` before the first list or draft: the never-contact list, what a cold email has to say, LinkedIn's limits, and how long to keep people's details. Where it and this page differ, the stricter rule holds.

```bash
python3 scripts/outreach_guard.py contacts people.csv --never never-contact.csv --out cleared.csv     # before drafting, and again just before a person sends
```

Only the people in `cleared.csv` go further. Exit code 2 means there is no usable never-contact list: stop and ask for it. "Nobody is on it" has to come from a person, never from you.

## Shared operating rules

- Read the GTM-OS `company-brain` files when available: ICP, personas, buyer language, approved claims, proof, exclusions and operating rules.
- Use the 31-signal taxonomy as a research checklist, not as a claim that a prospect intends to buy.
- Every signal needs a source and event date. Keep facts, hypotheses and unknowns separate.
- Keep company fit, persona fit, signal strength and evidence confidence visible as separate dimensions.
- Use minimum necessary prospect data and lawful, authorised data sources. No sensitive-trait targeting.
- Respect opt-outs, exclusions, cooldowns and platform limits.
- No scraping, automated profile visits, auto-connect, auto-send, account rotation or platform-limit evasion.
- A human reviews and sends every LinkedIn invite, message, InMail or comment.
- CRM writes, live integrations and scheduled automations require separate explicit approval.
- Approval to research or draft is not approval to send. Approval for one batch is not blanket approval for later batches.

## Files

- `references/buying-signals.md` — 31 signal types, weights, freshness decay and evidence confidence.
- `references/workflow.md` — operating architecture, state model, agent responsibilities and daily/weekly loops.
- `templates/sdr-brief.md` — campaign onboarding brief.
- `templates/signal-evidence.csv` — signal evidence intake.
- `templates/drafts.csv` — draft queue.
- `scripts/signal_score.py` — standard-library Python signal scoring utility.
- `references/signal-engine-integration.md` — account-level hand-off contract and runbook.

## Quick start

"Run the LinkedIn SDR Team for [offer] and [ICP]. Ask me the opening questions first, then create the operating brief, and stop before any outreach is sent."
