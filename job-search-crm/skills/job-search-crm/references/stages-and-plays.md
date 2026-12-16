# Stage rules, plays and the weekly review

Detail for `SKILL.md`. Read the section you need.

## Contents

- Target profile and priority tiers
- Stage exit facts
- Plays
- Follow-up cadence
- Measures and the weekly review
- Data rules

## Target profile and priority tiers

A job search has an ideal customer profile like any GTM motion: the employers worth your
time. Write it before adding companies, in two parts.

**Must-haves** (fail one and the company is not a target):
- the role exists or is likely (open posting, recent funding, a GTM team being built)
- you can legally work there in the stated work mode (location, visa sponsorship, remote rules)
- pay can meet your floor, if the posting or a trusted source says so

**Fit signals** (each one raises priority):
- their GTM stack matches tools you have shipped with (seen in the posting, their job ads or
  their engineering blog)
- stage and size you want (for example founding hire, seed to Series B)
- a warm path in (a referral, a shared community, a hiring manager who posts publicly)
- a hiring signal in the last 30 days (new GTM leader, funding, a cluster of GTM postings)

**Tiers**, stored in `companies.priority`:
- `high`: all must-haves and three or more fit signals, or a warm path. Research properly,
  ask for a referral first.
- `medium`: all must-haves and one or two fit signals. Apply with a short note to the
  hiring manager.
- `low`: must-haves unclear. Keep as Target Company until a signal appears; do not apply yet.

Mark each fact `sourced` (with where you saw it), `inferred` or `unknown` in the notes.
Never fill salary, sponsorship or stack from a guess.

## Stage exit facts

Move an application forward only when the fact that proves the stage is true. The check
script flags the ones marked *(checked)*.

| Stage | Enter when | Record at the same time |
|---|---|---|
| Target Company | Passes the must-haves | company, priority, posting link if there is one |
| Referral Requested | You have asked a named person to refer you | a contact with role Referral *(checked)*; the date |
| Applied | The application is submitted | `applied_at` *(checked)*; posting link or source *(checked)*; source |
| Recruiter Screen | A screen is booked or done | the recruiter as a contact; an `interview` activity |
| Hiring Manager | A hiring-manager conversation is booked or done | the hiring manager as a contact |
| GTME Take-Home | A take-home or build task was set | the due date as a task |
| Final Round | A final or panel round is booked | who you meet; prep task |
| Offer | A written or verbal offer exists | salary and terms in notes, sourced |
| Rejected | They said no, the role closed, you withdrew, or no reply after the last nudge | `rejection_reason` *(checked)* |

Keep stages forward-only, except moving to Rejected from any stage. If a closed role
reopens, add a new application rather than reviving the old one, so the funnel stays honest.

## Plays

Each play is one repeatable motion with a trigger, an action you take by hand, and a measure.
Record the play as the application's `source` so the funnel can compare them.

| Play (source) | Trigger | Your action | Measure |
|---|---|---|---|
| Referral | A high-priority company where you know someone, or someone who knows someone | Ask for a referral with a two-line reason and the posting link | reached Recruiter Screen ÷ reached Applied |
| Hiring Manager Outreach | Hiring manager is public and posts about the team | Apply, then a short note that links one relevant build | same |
| Recruiter Inbound | A recruiter writes to you | Reply within one working day; qualify role, pay range, sponsorship | same |
| Cold Apply / Job Board | Strong fit, no warm path | Apply with a tailored CV; follow up once on day five | same |
| Network | Met at an event, community or through content | Ask what the team needs; offer a relevant example | same |

Draft every message for the person to review and send. Never send, connect or message
anyone automatically, and never scrape a job board or a social network.

## Follow-up cadence

| After | Task | Due |
|---|---|---|
| Referral Requested or Applied | Follow up | 5 days after the stage began (the app's database creates this one) |
| Any interview stage | Thank-you note | the next day |
| No reply after the follow-up | One last nudge, or close it | when the application has been quiet for more than 7 days |
| Two follow-ups with no reply | Move to Rejected with reason No Response | then |

One open task per application at a time. Clear overdue tasks before starting new outreach.
`jobcrm.py plan` lists the tasks these rules call for that are not in your tasks table yet.

## Measures and the weekly review

Once a week, 15 minutes:

1. Run the check (`jobcrm.py check`, or the `job_search_duplicates` and
   `job_search_quiet_applications` views in the app's database) and fix what it lists.
2. Clear or reschedule overdue tasks.
3. Read the funnel by source (`jobcrm.py metrics`, or the `job_search_funnel` view):
   interview rate = applications that reached a first interview ÷ applications that reached
   Applied. This is the one number that says which play works.
4. Change one thing for next week (a play, a tier rule, the CV for one role type) and write it
   down with the date, so next week's numbers can be read against it.

Below about 20 applications per source the rates are noise. Read them as a direction, and
don't drop a play on fewer than 10 applications.

## Data rules

- One company per real company: match on name without case, spaces or legal suffixes, and on
  website domain. One application per company and job title. One contact per email or
  LinkedIn profile. The check script and the duplicates view use these keys.
- Merge, don't delete: keep the older record, move links to it, then remove the copy.
- Stage, stage dates and history are written by the database in the app. Do not edit
  `application_stage_history` by hand there; in a sheet you keep it yourself.
- `do_not_contact = true` means no new outreach to that person from any play, ever, until
  they write to you first.
- Private details (names, emails, notes on people) stay in your own Supabase project or
  sheet, never in a public repository, fixture, screenshot or commit.
