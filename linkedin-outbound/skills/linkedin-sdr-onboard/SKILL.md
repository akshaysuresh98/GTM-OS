---
name: linkedin-sdr-onboard
description: Set up a LinkedIn SDR motion by capturing the offer, ICP, personas, exclusions, proof, goals, sourcing rules and human approval gates. Use before processing a new campaign or prospect list.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# LinkedIn SDR Onboarding

Create the operating brief that every other LinkedIn SDR skill uses. Prefer existing GTM-OS company-brain files over asking the user to repeat known context.

## Collect and verify

1. **Offer:** product/service, problem solved, outcome, differentiators, pricing or buying motion if approved for disclosure.
2. **ICP:** industries, company size/stage, geography, business model, exclusions and disqualifiers.
3. **Buying group:** relevant functions, seniority, titles, likely champion, buyer and blockers.
4. **Proof:** approved case studies, metrics, customer names, claims and links. Mark missing proof as unknown; do not embellish.
5. **Buying signals:** events that make outreach timely, why each matters, acceptable sources and freshness window.
6. **Campaign objective:** qualified conversations, meetings or another explicit outcome; define the denominator and measurement window.
7. **Sender context:** whose LinkedIn profile is used, their relationship to the offer and any real experience that can be truthfully referenced.
8. **Guardrails:** excluded accounts/people, existing customers, active opportunities, competitors, prior contacts, opt-outs and cooldown period.
9. **Capacity:** daily review time and conservative invite/message caps that remain below current platform limits.
10. **Approval:** who reviews drafts, who may send, and which CRM or workflow writes require separate approval.

## Output

Write an `sdr-brief.md` with:
- offer and ICP summary;
- personas and account-selection rules;
- approved claims and proof;
- signal taxonomy and source policy;
- exclusions and suppression rules;
- campaign objective and baseline;
- sender and voice inputs;
- daily capacity and cadence;
- approval matrix;
- unresolved questions and assumptions.

Label each statement as **verified**, **user-provided**, **assumption** or **unknown**. Do not launch until critical unknowns affecting targeting or claims are resolved.

## Safety

Do not scrape LinkedIn or automate account activity. Do not infer sensitive personal attributes. Use user-provided exports, licensed sources and public professional information in line with their terms. Never send messages or update production systems.
