-- GTM-OS Job Search CRM v1.1
-- Follow-ups on create as well as on stage change, stage history and stage entry dates,
-- source and outcome fields, a do-not-contact flag, owner checks on activity rows,
-- last-contacted kept current from logged activity, and three read-only review views.
-- Safe to run more than once. Adds columns and objects; drops no data.

-- 1. New fields -------------------------------------------------------------------------

alter table public.applications
  add column if not exists source text,
  add column if not exists rejection_reason text,
  add column if not exists stage_entered_at timestamptz not null default now(),
  add column if not exists applied_at timestamptz;

alter table public.applications drop constraint if exists applications_source_check;
alter table public.applications add constraint applications_source_check check (
  source is null or source in (
    'Referral', 'Hiring Manager Outreach', 'Recruiter Inbound', 'Cold Apply', 'Job Board',
    'Network', 'Other'
  )
);

alter table public.applications drop constraint if exists applications_rejection_reason_check;
alter table public.applications add constraint applications_rejection_reason_check check (
  rejection_reason is null or rejection_reason in (
    'No Response', 'Rejected After Application', 'Rejected After Interview', 'Role Closed',
    'Withdrew', 'Offer Declined', 'Other'
  )
);

-- Rows from v1.0 would otherwise say they entered their stage today (the column default).
-- Use their last update time, the closest record v1.0 kept, without touching updated_at.
-- Runs once: only rows still on the default are later than their last update.
alter table public.applications disable trigger applications_set_updated_at;
update public.applications
set stage_entered_at = updated_at
where stage_entered_at > updated_at;
alter table public.applications enable trigger applications_set_updated_at;
-- applied_at stays empty for v1.0 rows: v1.0 never recorded it, so it is not guessed here.
-- The check script and the quiet view fall back to stage_entered_at.

alter table public.contacts
  add column if not exists do_not_contact boolean not null default false,
  add column if not exists source_note text;

-- 2. Stage history ----------------------------------------------------------------------

create table if not exists public.application_stage_history (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  application_id uuid not null references public.applications(id) on delete cascade,
  from_stage text,
  to_stage text not null,
  changed_at timestamptz not null default now()
);

create index if not exists application_stage_history_app_idx
  on public.application_stage_history(application_id, changed_at);
create index if not exists application_stage_history_user_idx
  on public.application_stage_history(user_id, changed_at desc);

alter table public.application_stage_history enable row level security;

drop policy if exists "Users read their own stage history" on public.application_stage_history;
create policy "Users read their own stage history" on public.application_stage_history
  for select to authenticated
  using (user_id = (select auth.uid()));

-- History is written only by the trigger below, so the browser gets read access only.
revoke all on public.application_stage_history from public, anon, authenticated;
grant select on public.application_stage_history to authenticated;

-- One starting row for applications created before this migration, so the review views
-- have a first stage to count from. Runs once: skipped for applications that have history.
insert into public.application_stage_history (user_id, application_id, from_stage, to_stage, changed_at)
select a.user_id, a.id, null, a.stage, a.stage_entered_at
from public.applications a
where not exists (
  select 1 from public.application_stage_history h where h.application_id = a.id
);

-- 3. Stage triggers ---------------------------------------------------------------------

-- Before write: stamp when the current stage began, and the first time it reached Applied.
create or replace function public.stamp_application_stage()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  if tg_op = 'INSERT' then
    new.stage_entered_at := now();
  elsif new.stage is distinct from old.stage then
    new.stage_entered_at := now();
  end if;
  if new.stage = 'Applied' and new.applied_at is null then
    new.applied_at := now();
  end if;
  return new;
end;
$$;

drop trigger if exists applications_stamp_stage on public.applications;
create trigger applications_stamp_stage
  before insert or update of stage on public.applications
  for each row execute function public.stamp_application_stage();

-- After write: one history row per real stage change (and one for the starting stage).
create or replace function public.record_application_stage()
returns trigger
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  if tg_op = 'INSERT' then
    insert into public.application_stage_history (user_id, application_id, from_stage, to_stage)
    values (new.user_id, new.id, null, new.stage);
  elsif new.stage is distinct from old.stage then
    insert into public.application_stage_history (user_id, application_id, from_stage, to_stage)
    values (new.user_id, new.id, old.stage, new.stage);
  end if;
  return new;
end;
$$;

revoke all on function public.record_application_stage() from public, anon, authenticated;

drop trigger if exists applications_record_stage on public.applications;
create trigger applications_record_stage
  after insert or update of stage on public.applications
  for each row execute function public.record_application_stage();

-- Follow-up task: v1.0 fired only on stage updates, so an application created straight
-- at Applied or Referral Requested got no task. It now fires on create too.
create or replace function public.create_application_follow_up()
returns trigger
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  company_name text;
  stage_changed boolean;
begin
  if tg_op = 'INSERT' then
    stage_changed := true;
  else
    stage_changed := new.stage is distinct from old.stage;
  end if;

  if stage_changed and new.stage in ('Applied', 'Referral Requested') then
    select c.name into company_name
    from public.companies c
    where c.id = new.company_id and c.user_id = new.user_id;

    insert into public.tasks (user_id, application_id, title, due_at, automated, trigger_stage)
    values (
      new.user_id,
      new.id,
      format('Follow up with %s about %s', coalesce(company_name, 'the company'), new.job_title),
      current_date + 5,
      true,
      new.stage
    )
    on conflict (application_id)
      where automated = true and completed_at is null and application_id is not null
      do nothing;
  end if;
  return new;
end;
$$;

revoke all on function public.create_application_follow_up() from public, anon, authenticated;

drop trigger if exists applications_create_follow_up on public.applications;
create trigger applications_create_follow_up
  after insert or update of stage on public.applications
  for each row execute function public.create_application_follow_up();

-- 4. Activity: owner checks and last-contacted -----------------------------------------

-- v1.0 checked only user_id. Every linked record must also belong to the signed-in owner.
drop policy if exists "Users manage their own activity" on public.activity_log;
create policy "Users manage their own activity" on public.activity_log
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (
    user_id = (select auth.uid())
    and (application_id is null or exists (
      select 1 from public.applications a where a.id = application_id and a.user_id = (select auth.uid())
    ))
    and (company_id is null or exists (
      select 1 from public.companies c where c.id = company_id and c.user_id = (select auth.uid())
    ))
    and (contact_id is null or exists (
      select 1 from public.contacts p where p.id = contact_id and p.user_id = (select auth.uid())
    ))
  );

-- Logging an email, call or interview moves last_contacted_at forward (never back).
-- Runs as the caller, so row-level security still applies to the update.
create or replace function public.touch_application_last_contacted()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  if new.application_id is not null and new.activity_type in ('email', 'call', 'interview') then
    update public.applications
    set last_contacted_at = new.happened_at
    where id = new.application_id
      and user_id = new.user_id
      and (last_contacted_at is null or last_contacted_at < new.happened_at);
  end if;
  return new;
end;
$$;

drop trigger if exists activity_log_touch_application on public.activity_log;
create trigger activity_log_touch_application
  after insert on public.activity_log
  for each row execute function public.touch_application_last_contacted();

-- 5. Review views (read-only, run as the signed-in user so RLS applies) ------------------

-- Funnel by source: how far each application has ever got, not only where it is now.
create or replace view public.job_search_funnel
with (security_invoker = true) as
with stage_order as (
  select array[
    'Target Company', 'Referral Requested', 'Applied', 'Recruiter Screen',
    'Hiring Manager', 'GTME Take-Home', 'Final Round', 'Offer'
  ]::text[] as stages
),
reached as (
  select
    a.id,
    coalesce(a.source, 'Unknown') as source,
    greatest(
      coalesce(array_position((select stages from stage_order), a.stage), 0),
      coalesce(max(array_position((select stages from stage_order), h.to_stage)), 0)
    ) as best_rank
  from public.applications a
  left join public.application_stage_history h on h.application_id = a.id
  group by a.id, a.source, a.stage
)
select
  source,
  count(*) as applications,
  count(*) filter (where best_rank >= 3) as reached_applied,
  count(*) filter (where best_rank >= 4) as reached_interview,
  count(*) filter (where best_rank >= 7) as reached_final_round,
  count(*) filter (where best_rank >= 8) as reached_offer,
  round(100.0 * count(*) filter (where best_rank >= 4)
        / nullif(count(*) filter (where best_rank >= 3), 0), 1) as interview_rate_pct
from reached
group by source;

-- Open applications with no contact for more than seven days.
create or replace view public.job_search_quiet_applications
with (security_invoker = true) as
select
  a.id as application_id,
  c.name as company_name,
  a.job_title,
  a.stage,
  coalesce(a.last_contacted_at, a.applied_at, a.stage_entered_at) as last_activity_at,
  (current_date - coalesce(a.last_contacted_at, a.applied_at, a.stage_entered_at)::date) as days_quiet,
  exists (
    select 1 from public.tasks t where t.application_id = a.id and t.completed_at is null
  ) as has_open_task
from public.applications a
join public.companies c on c.id = a.company_id
where a.stage not in ('Target Company', 'Offer', 'Rejected')
  and coalesce(a.last_contacted_at, a.applied_at, a.stage_entered_at) < now() - interval '7 days';

-- Likely duplicates to merge by hand: same company name ignoring case and spaces,
-- the same role twice at one company, or the same contact email or LinkedIn profile.
create or replace view public.job_search_duplicates
with (security_invoker = true) as
select 'company'::text as kind, lower(trim(name)) as match_key, array_agg(id order by created_at) as record_ids
from public.companies
group by lower(trim(name))
having count(*) > 1
union all
select 'application', company_id::text || ' / ' || lower(trim(job_title)), array_agg(id order by created_at)
from public.applications
group by company_id, lower(trim(job_title))
having count(*) > 1
union all
select 'contact_email', lower(trim(email)), array_agg(id order by created_at)
from public.contacts
where email is not null and trim(email) <> ''
group by lower(trim(email))
having count(*) > 1
union all
select 'contact_linkedin',
       rtrim(regexp_replace(lower(trim(linkedin_url)), '^https?://(www\.)?', ''), '/'),
       array_agg(id order by created_at)
from public.contacts
where linkedin_url is not null and trim(linkedin_url) <> ''
group by rtrim(regexp_replace(lower(trim(linkedin_url)), '^https?://(www\.)?', ''), '/')
having count(*) > 1;

revoke all on public.job_search_funnel, public.job_search_quiet_applications, public.job_search_duplicates
  from public, anon;
grant select on public.job_search_funnel, public.job_search_quiet_applications, public.job_search_duplicates
  to authenticated;
