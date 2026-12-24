# Job Search CRM

A private, single-user CRM for running a GTM Engineer job search like a focused account-based motion: research target companies, build relationships, track applications, and keep every follow-up visible.

There are two ways to run it, with the same screens, tables and rules:

| | On your computer | In your own Supabase project |
|---|---|---|
| Records | CSV files in a folder | Postgres with row-level security |
| Needs | Python 3.10 | A free Supabase account, and Vercel or another static host for a web address |
| Opens on | that computer only | any device, your phone included |
| Start | `python jobsearch.py practice my-practice`, then `serve my-practice` | see [Set up Supabase](#set-up-supabase) |

The app lives in `app/`. It uses React, TypeScript, Tailwind CSS, Supabase Auth and Postgres. The database migrations are deliberately the source of truth for the data model and security policies.

## Start on your computer

```bash
cd job-search-crm/app && npm install && npm run build && cd ../skills/job-search-crm/scripts
python jobsearch.py practice my-practice     # made-up roles, to learn on and to show people
python jobsearch.py serve my-practice        # opens the board at http://localhost:8800
python jobsearch.py start my-search          # your own: fill in my-search/profile.json and feeds.csv
```

`find` reads the public job feeds companies publish through Ashby, Lever and Greenhouse, `score` rates each role against your profile with the reason, `draft` checks an application before you read it, and `approve` waits for you to type the role's id. Nothing is sent. `python jobsearch.py -h` lists the rest. Your folder gets a `.gitignore`, so its records stay out of Git.

No app? The skill also runs the same CRM in Google Sheets, Excel or Notion, with the same tables and column names, and a script that checks it, plans follow-ups and shows the funnel. See [`skills/job-search-crm/templates/sheet-crm/README.md`](skills/job-search-crm/templates/sheet-crm/README.md).

## What it does

- A **Today** dashboard for open work, overdue and upcoming follow-ups, pipeline counts, and applications that have gone quiet for more than seven days.
- An **Applications** kanban board with drag-and-drop stage changes and a sortable list view.
- A page for each role: facts, fit score with its reason, the application draft and your approval, people, next steps, and everything that happened.
- "Not stated" kept apart from "no" for visas and work mode.
- Moving a role from its card with a menu as well as by dragging, so the board works on a phone. Closing one asks why.
- CSV import and export with the same columns.
- Filters for work mode and visa in the applications list.
- A **Recruiters & Hiring Managers** contact list for any company, with where you found each person and a "don't contact" mark.
- A **Tasks** view where follow-ups created by the database trigger can be completed.
- Stage history and stage dates: every stage change is recorded with its date, and the first date an application reached Applied is kept.
- Source and outcome on each application (Referral, Hiring Manager Outreach, Cold Apply and so on; and a rejection reason), so you can see which way in gets interviews.
- Read-only review views: the funnel by source, applications quiet for more than seven days, and likely duplicates.
- Owner-scoped row-level security on every table, including checks that linked records belong to the same owner. The browser uses only the Supabase anon key; never put a service-role key in the app.

## Pipeline

`Target Company → Referral Requested → Applied → Recruiter Screen → Hiring Manager → GTME Take-Home → Final Round → Offer → Rejected`

Stages and dropdown options live in [`app/src/config/crmSchema.ts`](app/src/config/crmSchema.ts). Keep that file in sync with the database check constraints when changing the workflow.

## Set up Supabase

1. Create a Supabase project.
2. Run each file in [`supabase/migrations/`](supabase/migrations/) in the SQL editor, oldest first: `20261216090000_job_search_crm.sql`, `20261216150000_job_search_crm_v1_1.sql`, then `20261224100000_job_search_crm_v1_2.sql`. The v1.1 and v1.2 files are safe on a project that already has data. v1.1 adds columns, a history table, triggers and views, and gives existing applications a starting history row. v1.2 adds the fit score, draft and visa status; a sponsorship "no" becomes "Not stated", because the old yes or no couldn't tell them apart. The app from this version needs v1.2.
3. Create your user in **Authentication → Users**. After the first user is created, disable public sign-ups in Auth settings.
4. Copy the project URL and anon key into `app/.env.local` using [`app/.env.example`](app/.env.example). The anon key is intended for browser use; RLS limits every query to the signed-in user's rows.

## Run and deploy

```bash
cd job-search-crm/app
npm install
npm run dev
```

To deploy on Vercel, import the GTM-OS repository, set the root directory to `job-search-crm/app`, use `npm run build` as the build command and `dist` as the output directory, then add `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` as environment variables.

## Follow-up automation

When an application is created at, or its stage changes to, `Applied` or `Referral Requested`, a Postgres trigger creates a follow-up task due in five days. (Before v1.1, an application created straight at Applied got no task.) The partial unique index prevents duplicate open automated follow-ups for the same application. Completing the task allows a later stage transition to create a new one.

The database triggers run on writes from the board, forms, and SQL alike. They also stamp stage dates, write the stage history, and move `last_contacted_at` forward when you log an email, call or interview in `activity_log`. They do not send messages. Review the task and contact the recruiter yourself.

## Data and privacy

- The app is intended for one signed-in owner. Each row has a `user_id`; RLS policies restrict reads and writes to `auth.uid()`.
- Do not store real recruiter details in this public repository. Job-search records should live in your Supabase project.
- Use fictional data for screenshots and demos. Avoid putting names, contact details, tokens, or project identifiers in commits.
- The migration grants browser access only to the `authenticated` role, enables RLS on all app tables, and uses no service-role credentials.

## Current scope

The CRM does not send email, apply for you, scrape job boards or create accounts. Finding and scoring roles runs in `jobsearch.py` and writes to the CSV folder; to use the results in Supabase, export the board and import the file there. There is no screen for deleting a record. The job feeds were checked against their published formats and recorded copies, not in a live run.

## Tests

- Migrations: `supabase/tests/run.sh` creates a throwaway database on a local Postgres, runs all three migrations (v1.1 and v1.2 twice), and checks follow-ups, stage history, last-contacted, drafts and approvals, visa status, the views and owner isolation. Never point it at a real project.
- Scripts: `cd skills/job-search-crm/scripts && python -m unittest test_jobcrm test_jobsearch` (20 tests; build the app first for the board test).
- App: `cd app && npm run build` type-checks and builds.

Licensed under GPL-3.0. See [`../LICENSE`](../LICENSE).

