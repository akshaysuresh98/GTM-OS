-- Tests for the v1.2 migration only, plus its hand-off from v1.1 rows. Fictional data.
\set ON_ERROR_STOP on
create or replace function pg_temp.check(ok boolean, what text) returns void language plpgsql as $$
begin
  if not coalesce(ok, false) then raise exception 'FAILED: %', what; end if;
  raise notice 'ok: %', what;
end $$;

reset role;
select pg_temp.check((select bool_and(visa_sponsorship = (visa_status = 'Available')) from public.applications), 'v1.1 rows: yes became Available, no became Not stated');
select pg_temp.check((select count(*) = 1 from pg_indexes where indexname = 'applications_one_per_link'), 'one row per job link');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', false);

insert into public.applications (id, company_id, job_title, stage, form_only, job_url)
values ('20000000-0000-0000-0000-0000000000f1', '10000000-0000-0000-0000-000000000001', 'Form only role', 'Applied', true, 'https://jobs.test/f1');
select pg_temp.check((select count(*) = 0 from public.tasks where application_id = '20000000-0000-0000-0000-0000000000f1'), 'form-only ad: no follow-up');
select pg_temp.check((select work_mode is null and visa_status = 'Not stated' from public.applications where id = '20000000-0000-0000-0000-0000000000f1'), 'not stated stays not stated');

do $$ begin
  insert into public.applications (company_id, job_title, job_url) values ('10000000-0000-0000-0000-000000000001', 'Same link', ' HTTPS://jobs.test/f1');
  raise exception 'FAILED: duplicate link was accepted';
exception when unique_violation then raise notice 'ok: the same job link is refused';
end $$;

insert into public.applications (id, company_id, job_title, draft, draft_status)
values ('20000000-0000-0000-0000-0000000000f2', '10000000-0000-0000-0000-000000000001', 'Draft role', 'First words', 'Approved');
select pg_temp.check((select draft_status = 'Draft' from public.applications where id = '20000000-0000-0000-0000-0000000000f2'), 'a new draft is never born approved');
update public.applications set draft_status = 'Approved' where id = '20000000-0000-0000-0000-0000000000f2';
update public.applications set draft = 'Other words', draft_status = 'Approved' where id = '20000000-0000-0000-0000-0000000000f2';
select pg_temp.check((select draft_status = 'Draft' from public.applications where id = '20000000-0000-0000-0000-0000000000f2'), 'editing a draft takes its approval away');
update public.applications set draft_status = 'Approved' where id = '20000000-0000-0000-0000-0000000000f2';
update public.applications set stage = 'Applied' where id = '20000000-0000-0000-0000-0000000000f2';
select pg_temp.check((select draft_status = 'Sent' from public.applications where id = '20000000-0000-0000-0000-0000000000f2'), 'applied: the approved draft is marked sent');
select pg_temp.check((select count(*) = 1 from public.tasks where application_id = '20000000-0000-0000-0000-0000000000f2' and completed_at is null), 'and a follow-up is open');
update public.applications set stage = 'Rejected', rejection_reason = 'No Response' where id = '20000000-0000-0000-0000-0000000000f2';
select pg_temp.check((select count(*) = 0 from public.tasks where application_id = '20000000-0000-0000-0000-0000000000f2' and completed_at is null), 'closing it closes the follow-up');

update public.applications set visa_sponsorship = true where id = '20000000-0000-0000-0000-0000000000f1';
select pg_temp.check((select visa_status = 'Available' from public.applications where id = '20000000-0000-0000-0000-0000000000f1'), 'an older client that sets the yes/no field still works');

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000b', false);
select pg_temp.check((select count(*) = 0 from public.applications where job_title in ('Form only role', 'Draft role')), 'another owner sees none of it');
