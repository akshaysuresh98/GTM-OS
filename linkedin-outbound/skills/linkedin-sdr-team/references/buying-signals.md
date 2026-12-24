# LinkedIn SDR Buying Signal Framework

Use this taxonomy to identify timing and relevance, not to claim that a person is ready to buy. A signal is usable only when it has a source URL or source identifier, an observation date, a target account/person, and a short factual description.

## Scoring principles

- Score company-level fit and person-level fit separately from buying-signal strength.
- Score observed events, not guesses about intent.
- A signal without evidence receives zero points.
- Prefer first-party sources: company announcements, job pages, product pages, leadership posts, public filings and event pages. Use reputable reporting where first-party evidence is unavailable.
- Record the exact source and date. Do not imply access to private profile activity.
- Do not use sensitive personal attributes, inferred health, political or religious views, or personal-life events.
- Avoid double-counting several descriptions of the same underlying event.
- Treat signal scores as prioritisation aids, not probabilities of purchase.

## 31 signal types

### A. Growth and expansion
1. **New funding** — a publicly announced funding round or strategic investment.
2. **Geographic expansion** — entry into a new market or region.
3. **New office or facility** — a publicly announced site opening or expansion.
4. **Rapid headcount growth** — sustained hiring across multiple teams.
5. **New business unit** — creation of a division, practice or revenue line.
6. **Acquisition or merger** — a completed or announced transaction that creates integration needs.

### B. Hiring and organisational change
7. **Relevant role opened** — hiring for a role directly connected to the problem your offer solves.
8. **Leadership appointment** — new executive or functional leader with a relevant mandate.
9. **Team build-out** — several related roles opened in a short window.
10. **Restructuring or reorganisation** — public organisational change likely to alter ownership or workflow.
11. **Leadership departure** — a publicly confirmed departure relevant to the buying group; handle neutrally and avoid personal speculation.

### C. Product and technology change
12. **Product launch** — new product, feature or platform release relevant to the offer.
13. **Product repositioning** — a material public change in positioning, packaging or target market.
14. **Technology migration** — public evidence of a platform migration or stack change.
15. **New integration or partnership** — a relevant ecosystem integration or strategic partnership.
16. **Legacy platform retirement** — public announcement of a tool or system being sunset.
17. **Digital transformation initiative** — a documented programme involving process or technology change.

### D. Commercial and market activity
18. **New market segment** — explicit move into a new customer segment or vertical.
19. **New pricing or packaging** — a material pricing, packaging or monetisation change.
20. **Go-to-market hiring or investment** — public evidence of a new sales, marketing, RevOps or customer function.
21. **Customer proof / case study** — a new public customer win or case study indicating strategic priority.
22. **Competitive displacement** — a public, attributable statement about replacing a competitor or changing provider.
23. **Demand generation push** — visible launch of a campaign, event series or new acquisition programme.

### E. Publicly expressed problems and priorities
24. **Relevant executive post** — a public post by a relevant leader describing a problem or priority.
25. **Repeated problem discussion** — multiple public statements from the company about the same operational challenge.
26. **Request for recommendations** — a public, explicit request for tool, vendor or solution recommendations.
27. **Public initiative deadline** — a stated launch, compliance, expansion or transformation deadline relevant to the offer.
28. **Event participation** — a relevant leader is speaking at or hosting a public event about the problem space.

### F. Buying and procurement evidence
29. **RFP / tender** — a public request for proposal or procurement notice.
30. **Vendor evaluation** — an explicit public statement that the company is evaluating solutions in the category.
31. **Budget or programme approval** — a public statement confirming a funded initiative or approved programme.

## Default signal weights

Use these as an initial rubric and tune them to the offer. They are not universal conversion probabilities.

| Weight | Meaning | Signal examples |
|---:|---|---|
| 5 | Explicit buying activity in the category | RFP or tender, vendor evaluation, approved budget, competitive displacement, request for recommendations |
| 4 | Strong, timely trigger | New funding, geographic expansion, acquisition, relevant role opened, leadership appointment, team build-out, product launch, technology migration, legacy platform retirement, transformation initiative, go-to-market hiring, repeated problem discussion, public deadline |
| 3 | Relevant priority | New office, new business unit, restructuring, repositioning, new segment, pricing change, executive post |
| 2 | Indirect trigger | Headcount growth, leadership departure, integration or partnership, case study, demand generation push |
| 1 | Weak context | Event participation |

`scripts/signal_score.py` uses these weights. A score of 100 means three fresh signals of weight 5.

## Freshness decay

Apply the following multiplier to the signal's base weight. Use the event date, not the date the analyst discovered it.

| Age | Multiplier |
|---|---:|
| 0–14 days | 1.00 |
| 15–30 days | 0.85 |
| 31–60 days | 0.65 |
| 61–90 days | 0.40 |
| 91–180 days | 0.20 |
| Over 180 days | 0.00 by default |

A signal with a longer-lived effect (for example, a major platform migration) may use a longer freshness window only when the analyst records why.

## Evidence confidence

- **High:** first-party source explicitly confirms the event.
- **Medium:** reputable third-party source, or a first-party source with incomplete detail.
- **Low:** indirect inference, weak source or unclear date. Low-confidence signals are research tasks, not personalisation material.

## Review output

For each lead, show the highest-value distinct signals, their source and date, freshness-adjusted score, evidence confidence, and a plain-English explanation. Keep the original source rows so the score is auditable.
