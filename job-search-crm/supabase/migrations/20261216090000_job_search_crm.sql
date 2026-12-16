-- GTM-OS Job Search CRM: private, owner-scoped records and idempotent follow-ups.
create extension if not exists pgcrypto;

create table if not exists public.companies (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null check (length(trim(name)) > 0),
  website text,
  industry text,
  priority text not null default 'medium' check (priority in ('low', 'medium', 'high')),
  created_at timestamptz not null default now(),
  unique (user_id, name)
);

create table if not exists public.contacts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  company_id uuid not null references public.companies(id) on delete cascade,
  name text not null check (length(trim(name)) > 0),
  role text not null check (role in ('Recruiter', 'Hiring Manager', 'Referral')),
  email text,
  linkedin_url text,
  notes text,
  created_at timestamptz not null default now()
);

create table if not exists public.applications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  company_id uuid not null references public.companies(id) on delete cascade,
  job_title text not null check (length(trim(job_title)) > 0),
  job_url text,
  salary_range text,
  work_mode text not null default 'Remote' check (work_mode in ('Remote', 'Hybrid', 'Onsite')),
  visa_sponsorship boolean not null default false,
  gtm_tech_stack text,
  last_contacted_at timestamptz,
  stage text not null default 'Target Company' check (stage in (
    'Target Company', 'Referral Requested', 'Applied', 'Recruiter Screen',
    'Hiring Manager', 'GTME Take-Home', 'Final Round', 'Offer', 'Rejected'
  )),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.tasks (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  application_id uuid references public.applications(id) on delete cascade,
  title text not null check (length(trim(title)) > 0),
  due_at date not null,
  completed_at timestamptz,
  automated boolean not null default false,
  trigger_stage text,
  created_at timestamptz not null default now()
);

create table if not exists public.activity_log (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  application_id uuid references public.applications(id) on delete cascade,
  company_id uuid references public.companies(id) on delete cascade,
  contact_id uuid references public.contacts(id) on delete set null,
  activity_type text not null check (activity_type in ('note', 'email', 'call', 'interview', 'stage_change')),
  body text not null,
  happened_at timestamptz not null default now()
);

create index if not exists companies_user_id_idx on public.companies(user_id);
create index if not exists contacts_user_id_idx on public.contacts(user_id);
create index if not exists contacts_company_id_idx on public.contacts(company_id);
create index if not exists applications_user_stage_idx on public.applications(user_id, stage);
create index if not exists applications_company_id_idx on public.applications(company_id);
create index if not exists tasks_user_due_at_idx on public.tasks(user_id, due_at) where completed_at is null;
create index if not exists activity_log_user_happened_at_idx on public.activity_log(user_id, happened_at desc);

-- At most one open automated follow-up per application. Completing it allows a later
-- transition into Applied or Referral Requested to create a fresh task.
create unique index if not exists tasks_one_open_auto_followup_per_application
  on public.tasks(application_id)
  where automated = true and completed_at is null and application_id is not null;

alter table public.companies enable row level security;
alter table public.contacts enable row level security;
alter table public.applications enable row level security;
alter table public.tasks enable row level security;
alter table public.activity_log enable row level security;

create policy "Users manage their own companies" on public.companies
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

create policy "Users manage their own contacts" on public.contacts
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (
    user_id = (select auth.uid())
    and exists (select 1 from public.companies c where c.id = company_id and c.user_id = (select auth.uid()))
  );

create policy "Users manage their own applications" on public.applications
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (
    user_id = (select auth.uid())
    and exists (select 1 from public.companies c where c.id = company_id and c.user_id = (select auth.uid()))
  );

create policy "Users manage their own tasks" on public.tasks
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (
    user_id = (select auth.uid())
    and (application_id is null or exists (
      select 1 from public.applications a where a.id = application_id and a.user_id = (select auth.uid())
    ))
  );

create policy "Users manage their own activity" on public.activity_log
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

revoke all on public.companies, public.contacts, public.applications, public.tasks, public.activity_log from public, anon;
grant usage on schema public to authenticated;
grant select, insert, update, delete on public.companies, public.contacts, public.applications, public.tasks, public.activity_log to authenticated;

create or replace function public.set_updated_at()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

drop trigger if exists applications_set_updated_at on public.applications;
create trigger applications_set_updated_at
  before update on public.applications
  for each row execute function public.set_updated_at();

create or replace function public.create_application_follow_up()
returns trigger
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  company_name text;
begin
  if new.stage is distinct from old.stage
     and new.stage in ('Applied', 'Referral Requested') then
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
  after update of stage on public.applications
  for each row execute function public.create_application_follow_up();

