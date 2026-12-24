# GTM-OS repository audit

**Audit date:** 2026-12-20  
**Scope:** Default branch, all 227 tracked file entries across the eight GTM modules, root documentation, representative Python utilities, automation entry points, the job-search CRM migrations and its SQL tests.

## Findings addressed

| Area | Finding | Change |
|---|---|---|
| Repository quality | CI built the React app but did not run the Python test suites or validate the source catalogue. | Added a repository quality workflow for Python compilation, available unit suites and source-library validation. |
| Signal Engine | Holdout accounts beyond the same numeric cap as active work were silently discarded, shrinking the control group and biasing measurement. | Holdout rows are now retained; the cap applies only to active work, and work-cap drops remain logged. |
| Signal Engine | A string beginning with http could pass as a source URL without being a valid absolute URL. | Added absolute HTTP(S) URL validation with a host requirement. |
| Signal Engine | Invalid daily caps, cooldowns and holdout shares were not rejected explicitly. | Added fail-closed argument validation for these limits. |
| Repository hygiene | Root ignore rules did not protect environment files or local database files consistently. | Expanded root ignore rules while allowing checked-in example env files. |
| Architecture docs | Root README described one shared table across systems and implied every action required per-action human approval, which did not match all module-specific flows. | Clarified module-level sources of truth and approval/automation boundaries. |

## Architecture reviewed

- Investor outreach, company brain, deal desk, job-search CRM, LinkedIn outbound, Signal Engine, campaign dashboard and source library.
- Agent Skill entry points and the documented hand-offs between research, drafting, review, approval and measurement.
- Job-search CRM RLS policies, owner checks, stage-history triggers, follow-up idempotency and read-only views.
- Automation shell entry points and whether they retain a human approval boundary before prospect-facing actions.

## Remaining limitations / follow-up

1. The job-search CRM README already documents that some v1.1 fields and the activity log are not yet exposed in the app UI. Database support does not mean the UI workflow is complete. Update, 24 December 2026: v1.2 adds these screens.
2. The Supabase migration suite requires a disposable local PostgreSQL instance; it is not run by the new Python-only quality workflow.
3. Third-party plan limits, prices, platform policies and linked source availability can change; revalidate them at the point of use.
4. This audit reviewed repository content through GitHub's file interface. It did not execute the code in a local checkout. The new CI workflow is the executable verification gate; its run result must be checked after GitHub Actions completes.

## Operating rule

Do not enable live sends, CRM writes, scheduled jobs, external integrations or production database changes merely because a script or skill supports them. Follow the approval boundary documented by the relevant module.

## Full audit, 2026-12-21

**Scope:** every module, skill header, Python test suite, module example, the source library and both CI workflows, run in a local checkout.

| Area | Finding | Change |
|---|---|---|
| Skill headers | 36 `SKILL.md` headers (35 generated modules and `linkedin-sdr-team`) and one template header had an unquoted colon in the description, so a YAML parser rejected them. Claude Code still loads such a skill but with no description, so it would not trigger; claude.ai uploads refuse it. | Descriptions are quoted. A new CI step, `.github/scripts/frontmatter_check.py`, fails on any header a skill loader would reject. |
| Signal Engine | An unused variable in `draft_gate.py` and an unused import in its tests. | Removed; tests still pass. |
| Everything else | All ten Python test suites, all module examples, compile, and source-library validation pass. No outside source names, private-only skills or private workflows are present. | None needed. |

## Skills audit, 2026-12-24

**Scope:** 57 skills, every one except the job search CRM. Each was read in full, installed alone in an empty folder, and had every command it prints run there.

| Area | Finding | Change |
|---|---|---|
| Installed alone | 38 of the 50 skills that are meant to work alone failed: their commands or links pointed at files in another module. | Each skill carries its own copy of the checks and references it uses. `.github/shared-files.json` lists the copies, `sync_shared.py` keeps them equal to the original, and `standalone_check.py` installs each skill alone and runs its commands. Both run in CI. |
| Promises | About a dozen skills promised something they did not contain, such as score weights, signal windows, an offer file or the eight opening questions. | The missing part was written, and each of the 35 generated modules has a finished, made-up example. |
| Their own checks | Some advice failed the module's own checks: a day 3, 7 and 14 follow-up rhythm, first messages of 75 to 100 words against a 300-character limit, and invite notes against a rule for exactly one question. | `lead_tracker.py` takes `--waits`, `draft_gate.py` has a `note` type, and the advice matches the checks. |
| Neighbours | Several skills answered to the same request. | Descriptions say when to use the skill, and each generated module has a "Use another skill when" section. The README has a chooser table. |
| Missing data | Most skills did not say what to do without a tool or a number. | Each generated module has an "If something is missing" section. |
| Facts | Out of date or wrong: how long the Meta Ad Library keeps ended ads, FAQ rich results in Google Search, what Google-Extended controls, which AI fetchers follow robots.txt, and the Make API limits per plan. | Corrected against each company's own pages in December 2026. |

Five skills needed nothing: deal-desk, campaign-dashboard, source-library, linkedin-sdr-onboard and the investor-outreach entry skill.

**Not tested:** a live agent working through each skill from start to finish, and any connected LinkedIn, ad, search or email account. LinkedIn's own help pages could not be read, so the invite note limit comes from a third-party help page and the skills say to check it.

## Opening questions, 2026-12-24

**Finding:** 42 skills listed opening questions, but none told the agent to wait for the answers, and 5 skills told it to ask only what it could not find itself. On a new install an agent could answer them alone and carry on.

**Change:**

- 50 skills now open with the same rule: send every question, end the turn, wait. What the agent already knows goes beside its question for a yes. "Not sure" and "pick for me" count when the person says them.
- Each carries `ask_first.py`, which keeps the person's answers in their project and stops with exit code 4 while one is open. With `--scheduled` it reports what is open and writes nothing.
- The lists in the 35 generated modules, agent-teams, growth-plays and campaign-dashboard kept their questions word for word. deal-desk, the investor-outreach entry skill and five LinkedIn skills had no list and got one; the other five had theirs reworded as questions.
- `linkedin-sdr-team` waits for the ten questions of `linkedin-sdr-onboard`, and the six investor steps wait for those of `investor-outreach`. `source-library` asks nothing: it only looks things up.
- The two daily scripts that can call an agent skip its drafting while a question is open.
- `.github/scripts/ask_first_check.py` runs in CI and fails when a skill, old or new, loses any of this.

## Agency GTM OS added, 2026-12-24

**Scope:** Frontal's public GTM OS (MIT, commit 26e80ad), 40 files, read in full before anything was run. Its launcher and onboarding script were not run.

| Area | Finding in the original | Change here |
|---|---|---|
| Database | Every table had a policy open to everyone, the one with client API keys too, and two tables had no row security. On a local PostgreSQL the public role could read a stored key. | Row security on, no policies, no rights for the public roles, and no table for keys. The same test now reads nothing. |
| Keys | Onboarding collects keys and stores them in the database, and a command prints them. | Keys stay in `.env` on one computer and are never printed. `workspace.py check` looks for keys before a commit. |
| Git | Two commands commit and push client work to main. | Client folders, exports, records and `.env` are ignored; commit only after a yes, no push unless asked. |
| Writes | Loading, logging and tracking write at once. | A preview and a code that fits only that change. |
| Third parties | Contact lists sent to a private server; a copy of a vendor's reference; other companies' emails in full; a scraper that Meta's terms don't allow and that isn't included. | Left out, or replaced by short pages in our own words. |
| Correctness | Campaign tracking used an Instantly address and Lemlist fields that their documentation doesn't have; a LinkedIn URL with a slash before `?` counted as a new person; client totals stopped at 1,000 rows. | Rebuilt from the vendors' documentation of December 2026, with a test for each. |

**Tested:** 37 tests, the example run, the skill installed alone, and the schema on PostgreSQL 16. **Not tested:** a real Supabase project, live answers from Instantly, Lemlist or Smartlead, and a full client run by an agent.
