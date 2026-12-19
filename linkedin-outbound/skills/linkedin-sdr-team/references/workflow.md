# LinkedIn SDR Team Workflow

## System map

```text
Operating brief
   ↓
Voice profile
   ↓
Lead intake → hygiene → exclusions → account/person fit
   ↓
31-signal research → evidence validation → prioritised queue
   ↓
Personalised draft → lint → human review
   ↓
Human sends in LinkedIn
   ↓
Reply classification → human response
   ↓
Outcome tracking → campaign retro → one controlled experiment
```

## Shared workspace

Keep the campaign's working files together. Recommended layout:

```text
campaigns/<campaign-name>/
  sdr-brief.md
  voice-profile.md
  exclusions.csv
  prospects.csv
  signal-evidence.csv
  scored-leads.csv
  drafts.csv
  tracker.csv
  reply-log.csv
  weekly-retro.md
  approvals/
```

Do not store passwords, session cookies, private messages unrelated to the campaign, or unnecessary personal data in this workspace.

## State model

Use explicit states so agents do not silently skip steps:

- `imported`
- `needs_research`
- `excluded`
- `qualified`
- `drafted`
- `needs_review`
- `approved_to_send`
- `sent_by_human`
- `replied`
- `positive`
- `not_now`
- `not_interested`
- `opted_out`
- `meeting_booked`
- `closed`

Only a human can move a record into `approved_to_send` or `sent_by_human`. An opt-out is terminal for promotional outreach unless the person independently re-initiates contact.

## Agent responsibilities

| Agent / skill | Input | Output | Must stop when |
|---|---|---|---|
| Onboard | Offer, ICP, context | SDR brief | Critical ICP or claim is unknown |
| Voice calibration | Sender-approved writing samples | Voice profile | Samples are unavailable or not authorised |
| Lead filter | Prospect CSV, exclusions, ICP | Clean list and scores | Source or consent basis is unclear |
| Draft outreach | Qualified lead + evidence | Message drafts | Evidence is missing or claim is unapproved |
| Reply handler | User-provided reply text | Classification + response draft | Opt-out or ambiguous intent |
| Campaign retro | Tracker export | Funnel diagnosis + experiment | Metric definitions are inconsistent |

## Human approval checkpoints

1. Approve the operating brief and targeting rubric.
2. Approve any new data source or enrichment method.
3. Review and approve the lead batch before outreach drafting at scale.
4. Review every message before sending.
5. Explicitly approve any CRM write, integration, schedule or live automation.
6. Review campaign experiments before changing targeting, volume or sequence rules.

Approval to research or draft is not approval to send. Approval for one batch is not blanket approval for future batches.

## Daily operating loop

1. Import only the new, authorised records.
2. Deduplicate and apply suppression rules.
3. Refresh evidence only from permitted sources.
4. Recalculate scores and produce a capped review queue.
5. Draft only for qualified records with usable evidence.
6. Run the linter and hand off the review list.
7. Human sends manually and records outcomes.
8. Triage supplied replies and honour opt-outs immediately.

## Weekly operating loop

1. Validate counts and event definitions.
2. Calculate each funnel conversion rate with its denominator.
3. Segment only where sample size permits.
4. Inspect a sample of accepted, rejected and unanswered messages.
5. Identify the earliest weak stage.
6. Select one experiment with a single primary variable.
7. Record hypothesis, cohort, guardrail, success metric and review date.
8. Do not increase volume to hide poor relevance or weak targeting.
