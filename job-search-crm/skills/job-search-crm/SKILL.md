---
name: job-search-crm
description: Run a GTM Engineer job search as a focused account pipeline. Use for target company research, application tracking, recruiter and hiring-manager relationship mapping, follow-up planning, and safe configuration of the GTM-OS Job Search CRM.
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Job Search CRM

Treat a job search as a relationship-driven GTM motion. The record is the company and role, the buying group is the recruiter, hiring manager and referral network, and the next step is a dated task.

## Workflow

1. Add a company and role as `Target Company`; capture the posting URL, work mode, salary range, sponsorship status and GTM stack evidence.
2. Identify a relevant recruiter, hiring manager or referral. Record the public source and relationship context in the CRM; mark assumptions clearly.
3. Move to `Referral Requested` or `Applied` only when that action has happened. The database creates one open follow-up task due in five days on either transition.
4. Record interview stages promptly and keep `last_contacted_at` current so the Today view can surface applications that have gone quiet.
5. Review overdue tasks before creating new outreach. Draft messages for the user to review; never contact a person automatically.

## Data rules

- Use the exact stages and dropdown values in `app/src/config/crmSchema.ts`; update the migration check constraints when changing them.
- Avoid duplicate company, contact and application records. Keep one application per distinct role.
- Keep private contact details in the user's Supabase project, never in this public repository, sample fixtures or commit history.
- Mark research as sourced, inferred or unknown. Do not invent salary, visa, stack or hiring-process details.
- The browser may use only the Supabase anon key. Row-level security must remain enabled on every table, with owner checks on all reads and writes.

## Approval gates

Prepare drafts and task plans freely. Stop for explicit user approval before sending an email, LinkedIn message or other communication; importing or bulk-editing real contact records; or enabling an external automation. Never scrape or bypass a job board's access controls.

## Configuration changes

Schema-first order: add a migration under `supabase/migrations/`, then update `app/src/config/crmSchema.ts`, the app form/list/board and this guide as needed. Keep the stage list, work-mode options and SQL check constraints aligned. Keep follow-up automation in Postgres so board, form and direct database updates behave the same way.

