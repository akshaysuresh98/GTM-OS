# Job Search CRM in Google Sheets, Excel or Notion

Use this when you don't want to run the Supabase app. The tables and column names are the
same as the app's database, so you can move to the app later by importing each tab, and a
CSV export from the app can be checked with the same script.

## Set up (about 10 minutes)

1. Make the tables: `python scripts/jobcrm.py init my-job-search` writes six CSV files.
2. Import each file as its own tab (Google Sheets: File → Import → Insert new sheet; Excel:
   Data → From Text/CSV) or as its own database (Notion: Import → CSV).
3. Add dropdowns (Data validation in Sheets and Excel, Select properties in Notion) for every
   column in the table below, using exactly these values. The check script rejects anything
   else, because a typo in a stage name quietly drops a row out of every count.
4. Keep one row per company, per person and per role. Search before you add.

| Tab | Column | Allowed values |
|---|---|---|
| applications | stage | Target Company, Referral Requested, Applied, Recruiter Screen, Hiring Manager, GTME Take-Home, Final Round, Offer, Rejected |
| applications | source | Referral, Hiring Manager Outreach, Recruiter Inbound, Cold Apply, Job Board, Network, Other |
| applications | rejection_reason | No Response, Rejected After Application, Rejected After Interview, Role Closed, Withdrew, Offer Declined, Other |
| applications | work_mode | Remote, Hybrid, Onsite, or blank when the ad doesn't say |
| applications | visa_status | Not stated, Available, Not available, Not needed |
| applications | draft_status | Draft, Approved, Sent |
| contacts | role | Recruiter, Hiring Manager, Referral |
| companies | priority | low, medium, high |
| activity_log | activity_type | note, email, call, interview, stage_change |

Dates are `YYYY-MM-DD`. True/false columns (`do_not_contact`, `visa_sponsorship`, `form_only`, `automated`)
take `true` or `false` (a ticked checkbox exports as `TRUE`, which also works). Give every row a
short `id` you never reuse, such as `c12`, `p40`, `a7`, and link rows by those ids.

## What the app does for you that a sheet does not

The app's database stamps stage dates, keeps stage history and creates follow-up tasks by
itself. In a sheet you do these by hand, so:

- When you change `stage`, also set `stage_entered_at` to today, set `applied_at` the first time
  it reaches Applied, and add a row to `application_stage_history` (from, to, date). If that
  feels like too much, log it in `activity_log` as `stage_change` with the body `From -> To`;
  the metrics read either.
- When you email, call or interview, add an `activity_log` row and update `last_contacted_at`.

## Weekly routine (15 minutes)

1. Export each tab as CSV into one folder (file names = tab names, e.g. `applications.csv`).
2. `python scripts/jobcrm.py check FOLDER` and fix what it lists.
3. `python scripts/jobcrm.py plan FOLDER --out planned.csv`, review the tasks, paste the ones
   you agree with into the tasks tab.
4. `python scripts/jobcrm.py metrics FOLDER` and note one thing to change next week.

The script reads files only. It never edits your sheet and never contacts anyone.

## When to move to the app

Move when you have more than about 40 open applications, when you keep forgetting the stage
dates, or when you want follow-ups created for you. Import companies first, then contacts,
then applications, then tasks, so every link points at a row that already exists.
