---
name: linkedin-sdr-onboard
description: Set up a LinkedIn SDR motion by capturing the offer, ICP, personas, exclusions, proof, goals, sourcing rules and human approval gates. Use before processing a new campaign or prospect list.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.1.0"
  part-of: gtm-os
---

# LinkedIn SDR Onboarding

Create the operating brief that every other LinkedIn SDR skill uses. If GTM-OS company-brain files exist, show what they say beside each question, so the person only has to confirm it.

## Start by asking
**Ask first, then stop.** Send all 10 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. **Offer:** what do you sell, which problem does it solve, with what outcome, what sets it apart, and which prices may be shared?
2. **ICP:** which industries, company sizes or stages, countries and business models, and who is ruled out?
3. **Buying group:** which functions, seniority and titles, and who is the likely champion, the buyer and the blocker?
4. **Proof:** which case studies, figures, customer names, claims and links are approved for use?
5. **Buying signals:** which events make a message timely, why does each matter, which sources are acceptable, and how long does each stay fresh?
6. **Campaign objective:** is the goal qualified conversations, meetings or something else, out of how many people, and over what period?
7. **Sender:** whose LinkedIn profile is used, how are they connected to the offer, and which real experience may they mention?
8. **Guardrails:** which accounts and people are off limits (customers, open deals, competitors, earlier contacts, opt-outs), and how long is the cooldown?
9. **Capacity:** how much review time is there a day, and how many invites and messages a day at most, below LinkedIn's current limits?
10. **Approval:** who reviews drafts, who may send, and which CRM or workflow writes need a separate yes?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

Mark missing proof as unknown; do not embellish.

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
