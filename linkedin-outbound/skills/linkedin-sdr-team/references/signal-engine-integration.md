# Signal Engine → LinkedIn SDR hand-off

The Signal Engine discovers and screens **accounts**. The LinkedIn SDR Team qualifies **people at those accounts** and runs the human-reviewed LinkedIn workflow. This adapter connects the two without confusing account-level evidence with person-level qualification.

## Run

From the GTM-OS root, after generating `today.csv` with Signal Engine:

```bash
python signal-engine/skills/signal-engine/scripts/export_linkedin.py runs/2026-12-20/today.csv --evidence-out campaigns/my-campaign/signal-evidence.csv --holdout-out campaigns/my-campaign/holdout.csv
```

Then:

1. Review the imported work evidence and confirm the source still supports the event.
2. Confirm or correct the signal type. The adapter maps `funding` → `New funding`, `new_leader` → `Leadership appointment`, and `hiring` → `Relevant role opened`. `other` is not guessed; it is reported as skipped for manual classification.
3. Set `evidence_confidence` to `high` or `medium` only after review, following `linkedin-outbound/skills/linkedin-sdr-team/references/buying-signals.md`. The adapter intentionally leaves it blank.
4. Add only verified, relevant people to the LinkedIn `prospects.csv` intake. The adapter does not invent names, profile URLs, job titles or person IDs.
5. Run the LinkedIn SDR Team's person-fit, suppression, cooldown and approval steps. Account fit does not establish person fit.
6. Keep `holdout.csv` separate. Holdout accounts are never imported into the outreach queue or contacted as part of the play. Use them only for the campaign's measurement.

## Data contract and safeguards

- The stable `prospect_id` in the evidence output is an account key (`account:<domain>`), not a LinkedIn member ID.
- Only rows explicitly marked `work` enter the evidence output; only rows marked `holdout` enter the separate control output. Missing or unknown groups fail closed.
- Every imported row must have a company, domain, absolute HTTP(S) source URL and ISO event date.
- Duplicate account + source + event-date rows are dropped.
- No evidence confidence, contact identity, LinkedIn profile, email, consent basis or personalisation claim is fabricated.
- This adapter writes local CSV files only. It does not access LinkedIn, send messages, update a CRM or schedule work.
