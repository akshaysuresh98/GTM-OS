-- Fictional data written under v1.0, before the v1.1 migration runs.
insert into auth.users (id) values
  ('00000000-0000-0000-0000-00000000000a'),
  ('00000000-0000-0000-0000-00000000000b');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', false);
insert into public.companies (id, name) values
  ('10000000-0000-0000-0000-000000000001', 'Example Analytics'),
  ('10000000-0000-0000-0000-000000000002', 'example analytics ');
insert into public.applications (id, company_id, job_title) values
  ('20000000-0000-0000-0000-000000000001', '10000000-0000-0000-0000-000000000001', 'GTM Engineer'),
  ('20000000-0000-0000-0000-000000000002', '10000000-0000-0000-0000-000000000001', 'Founding GTM Engineer');
update public.applications set stage = 'Applied' where id = '20000000-0000-0000-0000-000000000002';
reset role;

-- Make the v1.0 rows look a month old, as they would on a real project.
alter table public.applications disable trigger applications_set_updated_at;
update public.applications set created_at = '2026-11-01 09:00+00', updated_at = '2026-11-01 09:00+00';
alter table public.applications enable trigger applications_set_updated_at;
