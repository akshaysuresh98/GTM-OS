-- GTM-OS Job Search CRM v1.2
-- Fit score and reason, the application draft and its approval, "not stated" kept apart from "no" for
-- visas and work mode, ads that say "use the form only", when an ad was posted and last seen open, and
-- one row per job link. Safe to run more than once. Adds columns; drops no data.

-- 1. New fields -------------------------------------------------------------------------

alter table public.companies add column if not exists employees integer check (employees is null or employees >= 0);

alter table public.applications
  add column if not exists visa_status text,
  add column if not exists posted_on date,
  add column if not exists last_seen_open date,
  add column if not exists form_only boolean not null default false,
  add column if not exists fit_score integer,
  add column if not exists fit_reason text,
  add column if not exists draft text,
  add column if not exists draft_status text,
  add column if not exists notes text;

-- An ad that doesn't say how the work is done is not a remote job.
alter table public.applications alter column work_mode drop not null;
alter table public.applications alter column work_mode drop default;

-- v1.0's yes or no can't tell "no" from "the ad doesn't say". A yes is kept; a no becomes "Not stated".
alter table public.applications disable trigger applications_set_updated_at;
update public.applications
set visa_status = case when visa_sponsorship then 'Available' else 'Not stated' end
where visa_status is null;
alter table public.applications enable trigger applications_set_updated_at;
alter table public.applications alter column visa_status set default 'Not stated';
alter table public.applications alter column visa_status set not null;

alter table public.applications drop constraint if exists applications_visa_status_check;
alter table public.applications add constraint applications_visa_status_check
  check (visa_status in ('Not stated', 'Available', 'Not available', 'Not needed'));
alter table public.applications drop constraint if exists applications_fit_score_check;
alter table public.applications add constraint applications_fit_score_check
  check (fit_score is null or fit_score between 0 and 100);
alter table public.applications drop constraint if exists applications_draft_status_check;
alter table public.applications add constraint applications_draft_status_check
  check (draft_status is null or draft_status in ('Draft', 'Approved', 'Sent'));

-- 2. One row per job link ----------------------------------------------------------------
-- Skipped, with a message, if you already have duplicates: merge them first, then run this file again.

do $$
begin
  if exists (select 1 from public.applications where coalesce(trim(job_url), '') <> ''
             group by user_id, lower(trim(job_url)) having count(*) > 1) then
    raise notice 'Two applications share a job link. See job_search_duplicates, merge them, then run this again.';
  else
    create unique index if not exists applications_one_per_link
      on public.applications(user_id, lower(trim(job_url))) where coalesce(trim(job_url), '') <> '';
  end if;
end $$;

-- 3. Rules --------------------------------------------------------------------------------

-- Keeps the v1.0 column true for older clients, and puts an edited draft back to "Draft",
-- so an approval always belongs to the words that were approved.
create or replace function public.tidy_application()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  if tg_op = 'INSERT' then
    if new.visa_sponsorship and new.visa_status = 'Not stated' then new.visa_status := 'Available'; end if;
  elsif new.visa_sponsorship is distinct from old.visa_sponsorship and new.visa_status is not distinct from old.visa_status then
    new.visa_status := case when new.visa_sponsorship then 'Available' else 'Not stated' end;
  end if;
  new.visa_sponsorship := new.visa_status = 'Available';
  if coalesce(new.draft, '') = '' then
    new.draft_status := null;
  elsif tg_op = 'INSERT' or new.draft is distinct from old.draft then
    new.draft_status := 'Draft';
  end if;
  if new.stage = 'Applied' and new.draft_status = 'Approved' then
    new.draft_status := 'Sent';
  end if;
  return new;
end;
$$;

drop trigger if exists applications_tidy on public.applications;
create trigger applications_tidy
  before insert or update on public.applications
  for each row execute function public.tidy_application();

-- Follow-up: as in v1.1, except when the ad asks people to use the form and contact nobody.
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

  if stage_changed and not new.form_only and new.stage in ('Applied', 'Referral Requested') then
    select c.name into company_name
    from public.companies c
    where c.id = new.company_id and c.user_id = new.user_id;

    insert into public.tasks (user_id, application_id, title, due_at, automated, trigger_stage)
    values (
      new.user_id, new.id,
      format('Follow up with %s about %s', coalesce(company_name, 'the company'), new.job_title),
      current_date + 5, true, new.stage
    )
    on conflict (application_id)
      where automated = true and completed_at is null and application_id is not null
      do nothing;
  end if;

  -- A closed application needs no follow-up.
  if stage_changed and new.stage in ('Offer', 'Rejected') then
    update public.tasks set completed_at = now()
    where application_id = new.id and user_id = new.user_id and automated and completed_at is null;
  end if;
  return new;
end;
$$;

revoke all on function public.create_application_follow_up() from public, anon, authenticated;
