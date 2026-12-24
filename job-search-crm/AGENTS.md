# Job Search CRM Rules

## Stack and constraints
- Frontend: React + TypeScript + Tailwind CSS with accessible, reusable UI components.
- Backend: Supabase Postgres and Auth with row-level security.
- Deployment: Vercel static SPA; keep secrets out of browser bundles.

## Required practices
1. **Schema first:** add a SQL migration under `supabase/migrations/` before changing TypeScript types, forms, or views.
2. **RLS security:** enable and verify RLS on every table; scope every policy to the signed-in owner's `auth.uid()`, and check that every linked record (company, application, contact) belongs to the same owner. Never expose service-role keys in client code.
3. **Preserve the workflow:** keep authentication, pipeline board/list, search, work-mode and sponsorship filters, and task completion working.
4. **Database triggers:** create follow-up tasks in Postgres, not with browser timers. Make the trigger idempotent.
5. **Central config:** keep stages, contact roles, work modes, and application-field metadata in `app/src/config/crmSchema.ts` and align it with SQL constraints.
6. **Private data:** do not commit real job-search records, recruiter details, credentials, or project URLs.
7. **Never edit a migration that has run:** add a new file. Run `supabase/tests/run.sh` on a local Postgres after any migration change, and keep `skills/job-search-crm/scripts/jobcrm.py` allowed values in step with the SQL check constraints.
8. **Two stores, one set of rules:** the screens call `app/src/lib/store.ts` only. A rule in a database trigger must also be in `jobsearch.py` (the local store), with a test on both sides.
9. **Nothing leaves by itself:** no code here applies, sends or contacts. Read only feeds that companies publish for the public.
