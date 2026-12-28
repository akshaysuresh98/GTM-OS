# Data formats between modules

<!-- Written by .github/scripts/schema_check.py. Edit .github/schemas.json, then run it with --write. -->

Modules hand work to each other as plain CSV and markdown files. These are the ones more than one skill or script relies on, with the columns that have to be there. Every script lists the rest under `--help`. Dates are `YYYY-MM-DD`, files are UTF-8, and a company is known by its bare domain (`acme.example`), because names are spelled in many ways.

```
company-brain ─ who, what we say, proof ──────────────► every module
signal-engine ─ today.csv ─► export_linkedin.py ─ signal-evidence.csv ─► linkedin-outbound
              └ holdout and play_id ──► assignments.csv ─► campaign-dashboard ◄─ touches.csv, deals.csv ─ your CRM
never-contact.csv ─────────────────────────────────────► every module that writes to people
```

A CI check compares this page with the sample files and the scripts, and runs the hand-offs from start to end.

## never-contact.csv

Who must never be written to. Any one of the address columns is enough.

- **At least one of:** `email`, `domain`, `linkedin`, `company`
- **May also have:** `reason`, `date`
- **Made by:** a person, plus every opt-out the same day
- **Read by:** [outreach_guard.py](signal-engine/skills/signal-engine/scripts/outreach_guard.py), [lead_tracker.py](linkedin-outbound/skills/linkedin-outbound/scripts/lead_tracker.py), [li_queue.py](linkedin-outbound/skills/linkedin-outbound/scripts/li_queue.py), [list_clean.py](agency-gtm-os/skills/agency-gtm-os/scripts/list_clean.py)
- **Good to know:** The header row may be left out. In signal-engine this file is called exclusions.csv.

## exclusions.csv

The same list for companies, as signal-engine names it.

- **Columns:** `domain`
- **May also have:** `reason`
- **Made by:** a person, from the CRM
- **Read by:** [signal_queue.py](signal-engine/skills/signal-engine/scripts/signal_queue.py)

## candidates.csv

Companies with a dated signal, before screening.

- **Columns:** `company`, `website`, `signal_type`, `signal`, `signal_date`, `signal_link`, `fit`
- **May also have:** `tier`
- **Made by:** signal finder agents, or a data tool
- **Read by:** [signal_queue.py](signal-engine/skills/signal-engine/scripts/signal_queue.py)

## contacted.csv

When each company was last written to. A brain's accounts.csv works as it is.

- **Columns:** `domain`, `last_touch`
- **May also have:** anything else
- **Made by:** the CRM, or a brain folder
- **Read by:** [signal_queue.py](signal-engine/skills/signal-engine/scripts/signal_queue.py)

## today.csv

The screened companies, each marked work or holdout.

- **Columns:** `company`, `domain`, `signal_type`, `signal`, `signal_date`, `signal_link`, `group`
- **May also have:** `website`, `fit`, `tier`, `freshness`, `note`, `play_id`
- **Made by:** signal_queue.py screen
- **Read by:** [export_linkedin.py](signal-engine/skills/signal-engine/scripts/export_linkedin.py)

## signal-evidence.csv

One sourced signal a row, ready to score.

- **Columns:** `prospect_id`, `company`, `signal_type`, `signal_detail`, `source_url`, `observed_at`, `evidence_confidence`
- **May also have:** `source_name`, `analyst_note`
- **Made by:** export_linkedin.py, or an analyst
- **Read by:** [signal_score.py](linkedin-outbound/skills/linkedin-sdr-team/scripts/signal_score.py)

## prospects.csv

People to reach on LinkedIn. Only a clear n in excluded counts as checked.

- **Columns:** `person_id`, `name`, `company`, `profile_url`, `tier`, `signal`, `signal_source`, `signal_date`, `connection`, `excluded`, `last_contacted`
- **May also have:** `title`, `company_domain`, `owner`
- **Made by:** Sales Navigator, the CRM or a data provider, tidied by linkedin-lead-filter
- **Read by:** [li_queue.py](linkedin-outbound/skills/linkedin-outbound/scripts/li_queue.py)

## drafts.csv

One LinkedIn draft a row, with the source behind its personal line.

- **Columns:** `person_id`, `kind`, `text`, `source_used`
- **Made by:** linkedin-draft-outreach
- **Read by:** [li_queue.py](linkedin-outbound/skills/linkedin-outbound/scripts/li_queue.py)

## tracker.csv

What the sender did on LinkedIn and what came back.

- **Columns:** `date`, `person_id`, `action`, `accepted`, `replied`, `outcome`
- **Made by:** li_queue.py log
- **Read by:** [li_queue.py](linkedin-outbound/skills/linkedin-outbound/scripts/li_queue.py)

## leads.csv

The one table several outreach agents share: one row, one owner per lead.

- **Columns:** `name`, `company`, `profile`, `signal`, `signal_link`, `signal_date`, `score`, `status`, `last_message_date`, `follow_ups`, `angles_used`
- **May also have:** `fit`, `their_last_words`, `next_step`
- **Made by:** the agents, one stage at a time
- **Read by:** [lead_tracker.py](linkedin-outbound/skills/linkedin-outbound/scripts/lead_tracker.py)

## contacts and companies

Exports from any data tool. Headers are recognised under many names, listed in the script.

- **Columns:** `full_name`, `company_name`, `company_domain`, `linkedin_url`, `email`, `email_status`
- **May also have:** anything else
- **Made by:** Apollo, Clay, a data provider or a sheet
- **Read by:** [fields.py](agency-gtm-os/skills/agency-gtm-os/scripts/fields.py)

## touches.csv

Every message and meeting, for results. No module writes it: export it from your CRM or sending tool, with the play_id.

- **Columns:** `play_id`, `company_domain`, `channel`, `direction`, `outcome`, `occurred_at`
- **May also have:** `touch_id`
- **Made by:** your CRM or sending tool
- **Read by:** [dashboard.py](campaign-dashboard/skills/campaign-dashboard/scripts/dashboard.py)

## assignments.csv

Which companies were worked and which were held back, so a play's lift can be measured.

- **Columns:** `play_id`, `company_domain`, `arm`, `assigned_at`
- **Made by:** group and play_id in signal-engine's today.csv: work becomes treatment
- **Read by:** [dashboard.py](campaign-dashboard/skills/campaign-dashboard/scripts/dashboard.py)

## deals.csv

Deals credited to a play.

- **Columns:** `play_id`, `company_domain`, `amount`, `created_at`, `stage`, `close_date`
- **May also have:** `opp_id`
- **Made by:** your CRM
- **Read by:** [dashboard.py](campaign-dashboard/skills/campaign-dashboard/scripts/dashboard.py)

## open-deals.csv

The open pipeline. A missing column counts as unknown, never as good news.

- **Columns:** `deal_id`, `account`, `amount`, `stage`, `forecast_category`, `close_date`, `created_date`, `last_activity_date`, `next_step`, `next_step_date`
- **May also have:** `champion`, `economic_buyer_met`, `stakeholders_engaged`, `close_date_pushes`, `discount_pct`, `discount_approver`, `competitor`, `owner`
- **Made by:** your CRM, renamed by deal-desk/automations/map_columns.py
- **Read by:** [deal_risk.py](deal-desk/skills/deal-desk/scripts/deal_risk.py)

## jobs.csv

The schedule of a team of agents: an owner for every job, an approver for every job that acts.

- **Columns:** `name`, `cadence`, `kind`, `command`, `owner`, `shared_with`, `output`, `approver`, `budget_cap`, `after`
- **Made by:** each skill's templates/jobs.csv
- **Read by:** [schedule_check.py](agent-teams/skills/agent-teams/scripts/schedule_check.py)

## The company brain folder

The folder company-brain sets up. Every other module reads these when they exist, and falls back to its own templates/context.md.

| File in `context/` | Holds |
|---|---|
| `icp.md` | who to sell to |
| `personas.md` | who they are |
| `exclusions.md` | who never to contact, and where those lists come from |
| `positioning-and-messaging.md` | what we say |
| `approved-claims.md` | what we may claim |
| `proof.md` | results and customers, each with its source; draft_gate.py --proof reads it |
| `brand-voice.md` | how we sound; signal-engine calls it voice.md |
| `buyer-words.md` | what buyers really said |
| `competitors.md` | who else is in the deal |
| `pricing.md` | prices and discounts, internal only |
| `refusals.md` | drafts people turned down, and why |
| `rules.md` | corrections, newest first; a rule here wins |
