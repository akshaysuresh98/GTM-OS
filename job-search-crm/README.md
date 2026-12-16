# Job Search CRM

A private, single-user CRM for running a GTM Engineer job search like a focused account-based motion: research target companies, build relationships, track applications, and keep every follow-up visible.

The standalone app lives in `app/`. It uses React, TypeScript, Tailwind CSS, Supabase Auth and Postgres. The database migration is deliberately the source of truth for the data model and security policies.

## What it does

- A **Today** dashboard for open work, overdue and upcoming follow-ups, pipeline counts, and applications that have gone quiet for more than seven days.
- An **Applications** kanban board with drag-and-drop stage changes and a sortable list view.
- Application records with job title, URL, salary range, work mode, visa sponsorship, GTM tech stack, and last-contacted date.
- Filters for work mode and visa sponsorship in the applications list.
- A **Recruiters & Hiring Managers** contact list linked to target companies.
- A **Tasks** view where follow-ups created by the database trigger can be completed.
- Owner-scoped row-level security on every table. The browser uses only the Supabase anon key; never put a service-role key in the app.

## Pipeline

`Target Company → Referral Requested → Applied → Recruiter Screen → Hiring Manager → GTME Take-Home → Final Round → Offer → Rejected`

Stages and dropdown options live in [`app/src/config/crmSchema.ts`](app/src/config/crmSchema.ts). Keep that file in sync with the database check constraints when changing the workflow.

## Set up Supabase

1. Create a Supabase project.
2. Run [`supabase/migrations/20261216090000_job_search_crm.sql`](supabase/migrations/20261216090000_job_search_crm.sql) in the SQL editor.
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

When an application's stage changes to `Applied` or `Referral Requested`, a Postgres trigger creates a follow-up task due in five days. The partial unique index prevents duplicate open automated follow-ups for the same application. Completing the task allows a later stage transition to create a new one.

The database trigger runs on updates from the board, forms, and SQL alike. It does not send messages. Review the task and contact the recruiter yourself.

## Data and privacy

- The app is intended for one signed-in owner. Each row has a `user_id`; RLS policies restrict reads and writes to `auth.uid()`.
- Do not store real recruiter details in this public repository. Job-search records should live in your Supabase project.
- Use fictional data for screenshots and demos. Avoid putting names, contact details, tokens, or project identifiers in commits.
- The migration grants browser access only to the `authenticated` role, enables RLS on all app tables, and uses no service-role credentials.

## Current scope

The scaffold includes authentication, application board/list, stage updates, company and contact records, task completion, and the Today dashboard. The migration also creates an activity log table for future notes and interaction history. It does not send email, scrape job boards, or create accounts automatically.

Licensed under GPL-3.0. See [`../LICENSE`](../LICENSE).

