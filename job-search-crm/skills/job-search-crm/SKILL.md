---
name: job-search-crm
description: Run a GTM Engineer job search as an account-based pipeline, in the GTM-OS Job Search CRM app (on your computer or in Supabase) or in Google Sheets, Excel or Notion. Use to set up the CRM, find and score open roles, prepare applications that wait for approval, define target companies and priority tiers, track applications and recruiter, hiring-manager and referral contacts, plan follow-ups, check for duplicates and missing facts, read the funnel by source, or change the CRM's schema safely.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.3.0"
  part-of: gtm-os
---

# Job Search CRM

A job search is a GTM motion: the accounts are target companies, the buying group is the
recruiter, the hiring manager and anyone who can refer you, the plays are how you get in,
and every next step is a dated task. This skill runs it in the five stages of the GTM
Engineering field guide, in order. Later stages never skip an earlier one.

Files in this skill: `scripts/jobcrm.py` (sheet setup, checks, follow-up plan, funnel),
`scripts/jobsearch.py` (find, score, draft check, approval, daily list, local board),
`examples/practice/` (made-up profile, job feeds and drafts),
`templates/sheet-crm/README.md` (Sheets, Excel and Notion setup),
`references/stages-and-plays.md` (tiers, stage exit facts, plays, cadence, weekly review).
The app, its database migrations and their tests are in the module's `app/` and `supabase/`
folders; the skill works without them on the sheet path.

## Start by asking
**Ask first, then stop.** Send all 4 questions below in one message, end your turn and wait. Do no research, plan, draft or file until the person has answered every one. That holds on a new install, and when their request already seems to cover it.

1. **Goal:** which roles do you want (for example founding or entry-level GTM Engineer), by when, and how many live applications at once?
2. **Constraints:** where can you work, in which work mode, do you need visa sponsorship, and what is your pay floor?
3. **Tooling:** do you want the app on your computer (no account), the app on Supabase (phone too), or a CRM in Google Sheets, Excel or Notion?
4. **Channels:** which ways in will you use (referrals, hiring-manager notes, recruiters, job boards, events, content), and how many hours a week do you have?

- What you already know (from their message, memory, a file or a website) goes beside its question for them to confirm. It's an answer once they do.
- "None", "not sure" and "pick for me" are answers when they say them, never when you do.
- Then, from their project folder, run `python3 <this skill's folder>/scripts/ask_first.py`. It keeps the answers and stops with exit code 4 while one is open: ask for exactly that, and wait.
- When someone starts this again, show the saved answers and ask what has changed. A scheduled run has nobody to ask: it runs the script with `--scheduled` first and, on exit code 4, reports the open questions and does nothing else.

With no CRM, use the local app; do not ask them to buy one.

## 1. Diagnose and define

- Write the target profile: must-haves and fit signals, then the three priority tiers
  (`references/stages-and-plays.md`, first section).
- If a CRM already exists, run `jobcrm.py check` on an export first and fix what it lists
  before adding anything new. Bad data compounds.
- Agree the pipeline stages and what proves each one (stage exit facts). The stages are
  fixed in the app's `app/src/config/crmSchema.ts`; the sheet path uses the same names.

## 2. Model and build intelligence

- Records: companies → contacts and applications → tasks, activity and stage history. One row
  per real company, person and role; search before adding (match keys in the reference).
- Research each target company from public sources: posting link, work mode, salary range,
  sponsorship, GTM stack evidence, a hiring signal. Mark each fact sourced, inferred or
  unknown. Never invent salary, visa, stack or process details.
- Set `priority` from the tier rules, and a contact's `source_note` to where you found them.
  Set `do_not_contact` when someone asks not to be contacted.

## 3. Design plays

- Pick at most three plays to run at once (Referral, Hiring Manager Outreach, Recruiter
  Inbound, Cold Apply, Job Board, Network), each with its trigger, action and measure.
- Set the application's `source` to the play, so the funnel can compare them later.
- Follow the cadence: follow up five days after applying or asking for a referral, a
  thank-you the day after each interview, one last nudge after seven quiet days, then close
  as Rejected with reason No Response.
- Draft messages for the person to review. Keep them short and specific to the role.

## 4. Engineer, integrate and operate

**Local path (no account).** `jobsearch.py start FOLDER`, then help them fill `profile.json` with
facts they can prove, never invented ones, and `feeds.csv` with companies from their target list.
Run `find` and `score`, read the reasons with them, and correct the profile when a score is wrong.
For each application: read the ad, write 40 to 180 words from the profile's facts, save it with
`draft`, fix what the check lists, and stop. The person reads it and runs `approve` themselves,
then sends it themselves. `move` and `log` record what happened. When an ad says to use the form
only, set `form_only` and contact nobody.

**App path (Supabase).** Run every file in `supabase/migrations/` in order, then the app (see
the module README). The database does the operating work: it stamps `stage_entered_at` and
`applied_at`, writes `application_stage_history`, creates the five-day follow-up when an
application is created at or moved to Applied or Referral Requested (never twice while one is
open), and moves `last_contacted_at` forward when an email, call or interview is logged. Three
read-only views serve the weekly review: `job_search_funnel`, `job_search_quiet_applications`,
`job_search_duplicates`.

**Sheet path (Google Sheets, Excel, Notion).** Follow `templates/sheet-crm/README.md`:
`jobcrm.py init`, import each CSV as a tab or database, add the dropdowns. You keep stage dates
and history by hand; `jobcrm.py plan` lists the follow-up tasks the rules call for.

**Schema changes (app path).** Schema first: a new migration under `supabase/migrations/`
(never edit one that has already run), then `app/src/config/crmSchema.ts` and `app/src/types.ts`,
then forms and views, then this skill and `jobcrm.py`'s allowed values. Keep stages, dropdowns
and SQL check constraints identical. Keep automation in Postgres so the board, forms and direct
SQL behave the same. Every table keeps row-level security scoped to `auth.uid()`, including
checks that linked records belong to the same owner. The browser uses only the anon key.

## 5. Measure, learn and optimise

Weekly, 15 minutes (`references/stages-and-plays.md`, last sections): run the check, clear
overdue tasks, read the interview rate by source, change one thing and write it down with the
date. Below about 20 applications per source, read rates as a direction only.

## Approval gates

Prepare drafts, task plans, research notes and migrations freely. Stop for the person's
explicit yes before: sending an email, LinkedIn message or any other communication; importing,
merging or bulk-editing real records; running a migration on their live Supabase project;
or turning on any external automation, webhook or sender. Never scrape or get around a job
board's or social network's access controls. Never put real names, contact details, keys or
project URLs in this public repository, its fixtures or its commits.

## Tests

- Scripts: `cd scripts && python -m unittest test_jobcrm test_jobsearch`
- Migrations: `supabase/tests/run.sh` against a throwaway local Postgres (never a real project).
