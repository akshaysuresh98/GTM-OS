-- Tables for the agency-gtm-os skill. Run once in the SQL editor of a new Supabase project.
-- Row security is on and there are no policies, so the public key can read and write nothing.
-- The scripts use the secret key, which skips row security. Keep it on your own computer.
-- Made by: python3 scripts/store.py schema

-- one row per company you run outbound for
create table gtm_clients (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  display_name text not null,
  status text default 'active',
  website text,
  offer text,
  icp text,
  approver text,
  notes text,
  created_at timestamptz not null default now()
);
alter table gtm_clients enable row level security;
revoke all on gtm_clients from anon, authenticated;
grant select, insert, update on gtm_clients to service_role;

-- one row per file loaded
create table gtm_lists (
  id uuid primary key default gen_random_uuid(),
  client_id uuid references gtm_clients(id) on delete cascade not null,
  name text not null,
  kind text not null,
  source text,
  row_count integer default 0,
  loaded_by text,
  created_at timestamptz not null default now()
);
alter table gtm_lists enable row level security;
revoke all on gtm_lists from anon, authenticated;
grant select, insert, update on gtm_lists to service_role;
create index on gtm_lists (client_id);

-- scored companies
create table gtm_companies (
  id uuid primary key default gen_random_uuid(),
  client_id uuid references gtm_clients(id) on delete cascade not null,
  list_id uuid references gtm_lists(id) on delete set null,
  company_name text,
  domain text,
  company_linkedin_url text,
  industry text,
  employee_count integer,
  revenue text,
  location text,
  country text,
  founded_year integer,
  funding_stage text,
  description text,
  score numeric,
  tier text,
  score_reason text,
  scoring_model text,
  source text,
  extra jsonb,
  created_at timestamptz not null default now()
);
alter table gtm_companies enable row level security;
revoke all on gtm_companies from anon, authenticated;
grant select, insert, update on gtm_companies to service_role;
create index on gtm_companies (client_id);

-- people at those companies
create table gtm_contacts (
  id uuid primary key default gen_random_uuid(),
  client_id uuid references gtm_clients(id) on delete cascade not null,
  list_id uuid references gtm_lists(id) on delete set null,
  full_name text,
  first_name text,
  last_name text,
  title text,
  seniority text,
  department text,
  linkedin_url text,
  email text,
  email_status text,
  phone text,
  location text,
  country text,
  company_name text,
  company_domain text,
  company_linkedin_url text,
  persona text,
  tier text,
  source text,
  extra jsonb,
  created_at timestamptz not null default now()
);
alter table gtm_contacts enable row level security;
revoke all on gtm_contacts from anon, authenticated;
grant select, insert, update on gtm_contacts to service_role;
create index on gtm_contacts (client_id);

-- what was sent to whom, and why
create table gtm_campaigns (
  id uuid primary key default gen_random_uuid(),
  client_id uuid references gtm_clients(id) on delete cascade not null,
  name text not null,
  status text default 'draft',
  angle text,
  audience text,
  platform text,
  platform_id text,
  approved_by text,
  launched_on date,
  created_at timestamptz not null default now()
);
alter table gtm_campaigns enable row level security;
revoke all on gtm_campaigns from anon, authenticated;
grant select, insert, update on gtm_campaigns to service_role;
create index on gtm_campaigns (client_id);

-- what worked and what didn't, with the numbers behind it
create table gtm_lessons (
  id uuid primary key default gen_random_uuid(),
  client_id uuid references gtm_clients(id) on delete cascade not null,
  category text not null,
  label text not null,
  lesson text not null,
  status text default 'observed',
  campaigns integer default 1,
  contacted integer,
  replies integer,
  positive_replies integer,
  meetings integer,
  next_step text,
  logged_by text,
  created_at timestamptz not null default now()
);
alter table gtm_lessons enable row level security;
revoke all on gtm_lessons from anon, authenticated;
grant select, insert, update on gtm_lessons to service_role;
create index on gtm_lessons (client_id);

-- who did what, when
create table gtm_sessions (
  id uuid primary key default gen_random_uuid(),
  client_id uuid references gtm_clients(id) on delete cascade not null,
  who text not null,
  summary text not null,
  files text,
  created_at timestamptz not null default now()
);
alter table gtm_sessions enable row level security;
revoke all on gtm_sessions from anon, authenticated;
grant select, insert, update on gtm_sessions to service_role;
create index on gtm_sessions (client_id);
