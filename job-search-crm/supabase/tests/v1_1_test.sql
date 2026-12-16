-- Tests for the v1.1 migration only, plus its hand-off from v1.0 data and the v1.0 index.
-- Fictional data. Each check raises an error if it fails.
\set ON_ERROR_STOP on

create or replace function pg_temp.check(ok boolean, what text) returns void
language plpgsql as $$
begin
  if not coalesce(ok, false) then raise exception 'FAILED: %', what; end if;
  raise notice 'ok: %', what;
end $$;

-- Hand-off from v1.0: existing rows got one starting history row each, nothing else changed.
select pg_temp.check((select count(*) = 2 from public.application_stage_history), 'backfill: one history row per v1.0 application');
select pg_temp.check((select count(*) = 1 from public.tasks), 'v1.0 follow-up task kept, none added by the migration');
select pg_temp.check((select bool_and(stage_entered_at = '2026-11-01 09:00+00' and updated_at = '2026-11-01 09:00+00')
  from public.applications), 'v1.0 rows: stage_entered_at taken from their last update, updated_at untouched');
select pg_temp.check((select bool_and(changed_at = '2026-11-01 09:00+00') from public.application_stage_history),
  'backfill history rows dated from the last update');
select pg_temp.check((select bool_and(applied_at is null) from public.applications), 'v1.0 rows: applied_at not guessed');

set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', false);

-- 1. Created straight at Applied: follow-up task, history row, dates stamped.
insert into public.applications (id, company_id, job_title, stage, source)
values ('20000000-0000-0000-0000-000000000003', '10000000-0000-0000-0000-000000000002', 'GTM Engineer', 'Applied', 'Referral');
select pg_temp.check((select count(*) = 1 from public.tasks
  where application_id = '20000000-0000-0000-0000-000000000003' and automated and completed_at is null
    and due_at = current_date + 5 and trigger_stage = 'Applied'), 'insert at Applied creates one follow-up due in 5 days');
select pg_temp.check((select applied_at is not null and stage_entered_at is not null from public.applications
  where id = '20000000-0000-0000-0000-000000000003'), 'insert at Applied stamps applied_at and stage_entered_at');
select pg_temp.check((select count(*) = 1 from public.application_stage_history
  where application_id = '20000000-0000-0000-0000-000000000003' and from_stage is null and to_stage = 'Applied'), 'insert writes a starting history row');

-- 2. Created at Target Company: no task.
insert into public.applications (id, company_id, job_title)
values ('20000000-0000-0000-0000-000000000004', '10000000-0000-0000-0000-000000000001', 'RevOps Engineer');
select pg_temp.check((select count(*) = 0 from public.tasks where application_id = '20000000-0000-0000-0000-000000000004'), 'insert at Target Company creates no task');

-- 3. Stage changes: history per real change, no duplicate open follow-up (v1.0 index).
update public.applications set stage = 'Referral Requested' where id = '20000000-0000-0000-0000-000000000001';
update public.applications set stage = 'Referral Requested' where id = '20000000-0000-0000-0000-000000000001';
update public.applications set stage = 'Applied' where id = '20000000-0000-0000-0000-000000000001';
select pg_temp.check((select count(*) = 3 from public.application_stage_history
  where application_id = '20000000-0000-0000-0000-000000000001'), 'history: backfill row + two real changes, no row for a repeat');
select pg_temp.check((select count(*) = 1 from public.tasks
  where application_id = '20000000-0000-0000-0000-000000000001' and completed_at is null), 'still one open follow-up after Referral Requested then Applied');
select pg_temp.check((select applied_at is not null from public.applications where id = '20000000-0000-0000-0000-000000000001'), 'applied_at stamped on update to Applied');

-- 4. Logged activity moves last_contacted_at forward only.
insert into public.activity_log (application_id, activity_type, body, happened_at)
values ('20000000-0000-0000-0000-000000000003', 'email', 'Sent a follow-up', now());
insert into public.activity_log (application_id, activity_type, body, happened_at)
values ('20000000-0000-0000-0000-000000000003', 'call', 'Older call logged late', now() - interval '3 days');
insert into public.activity_log (application_id, activity_type, body, happened_at)
values ('20000000-0000-0000-0000-000000000003', 'note', 'A note does not count', now() + interval '1 day');
select pg_temp.check((select last_contacted_at > now() - interval '1 minute' and last_contacted_at <= now()
  from public.applications where id = '20000000-0000-0000-0000-000000000003'), 'email sets last_contacted_at; older call and note do not move it');

-- 5. History is read-only for the browser role.
do $$ begin
  insert into public.application_stage_history (user_id, application_id, to_stage)
  values ('00000000-0000-0000-0000-00000000000a', '20000000-0000-0000-0000-000000000001', 'Offer');
  raise exception 'FAILED: browser role could write stage history';
exception when insufficient_privilege then raise notice 'ok: browser role cannot write stage history';
end $$;

-- 6. New picklists reject unknown values.
do $$ begin
  update public.applications set source = 'Spam List' where id = '20000000-0000-0000-0000-000000000004';
  raise exception 'FAILED: unknown source accepted';
exception when check_violation then raise notice 'ok: unknown source rejected';
end $$;

-- 7. Views for owner A.
select pg_temp.check((select applications = 1 and reached_applied = 1 from public.job_search_funnel where source = 'Referral'), 'funnel counts the Referral application');
select pg_temp.check((select reached_applied = 2 from public.job_search_funnel where source = 'Unknown'), 'funnel counts reached Applied from history');
select pg_temp.check((select count(*) >= 1 from public.job_search_duplicates where kind = 'company'), 'duplicates view finds the same company typed twice');
select pg_temp.check((select count(*) = 1 and bool_and(application_id = '20000000-0000-0000-0000-000000000002')
  from public.job_search_quiet_applications), 'quiet view lists the month-old v1.0 application, not the fresh ones');
reset role;
update public.applications set applied_at = now() - interval '10 days', stage_entered_at = now() - interval '10 days', last_contacted_at = null
where id = '20000000-0000-0000-0000-000000000002';
set role authenticated;
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', false);
select pg_temp.check((select days_quiet = 10 and has_open_task from public.job_search_quiet_applications
  where application_id = '20000000-0000-0000-0000-000000000002'), 'quiet view shows an application with 10 days of no contact');

-- 8. Another owner sees nothing of A and cannot link activity to A's records.
select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000b', false);
select pg_temp.check((select count(*) = 0 from public.application_stage_history), 'owner B sees no history of A');
select pg_temp.check((select count(*) = 0 from public.job_search_funnel), 'owner B sees an empty funnel');
select pg_temp.check((select count(*) = 0 from public.job_search_duplicates), 'owner B sees no duplicates of A');
do $$ begin
  insert into public.activity_log (application_id, activity_type, body)
  values ('20000000-0000-0000-0000-000000000003', 'email', 'should be refused');
  raise exception 'FAILED: owner B linked activity to A''s application';
exception when insufficient_privilege then raise notice 'ok: owner B cannot link activity to A''s application';
end $$;
reset role;
select pg_temp.check((select last_contacted_at <= now() from public.applications where id = '20000000-0000-0000-0000-000000000003'), 'A''s application untouched by B');
