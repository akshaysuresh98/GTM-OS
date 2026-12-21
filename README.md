# GTM-OS

Reusable GTM Engineering systems: the operating models, AI agent prompts, code and step-by-step guides behind real go-to-market builds. Each one is free of personal and company data, so you can adapt it for your own start-up.

## Modules

| Module | What it does | Default stack | Start here |
|---|---|---|---|
| [investor-outreach](investor-outreach/) | Finds and researches investors, writes a personal opener and has AI fact-check it. You approve each one, it sends a 3-email sequence and stops when they reply, then it adds only the interested investors to your CRM. | Clay · Google Sheets · Make · Zoho Mail · Claude Code · optional CRM | [README](investor-outreach/README.md) |
| [company-brain](company-brain/) | One shared folder every person and AI agent reads before GTM work: ICP, personas, buyers' own words, approved claims and sourced proof. Corrections become rules every agent follows, and a weekly review shows what is still a guess. | Any agent that reads files · Python 3 | [README](company-brain/README.md) |
| [deal-desk](deal-desk/) | Call prep, objection maps, demo follow-ups, pricing and discount guardrails, plus a deal risk read, forecast check and Monday pipeline brief from a CRM export. | CSV export from any CRM · Python 3 · Claude Code | [README](deal-desk/README.md) |
| [job-search-crm](job-search-crm/) | Private GTM Engineer job search CRM: target companies and tiers, recruiter and referral relationships, an applications pipeline with stage history, five-day follow-up tasks, a Today dashboard and a weekly funnel by source. Runs as an app or in a spreadsheet. | React · TypeScript · Supabase · Vercel, or Google Sheets · Excel · Notion with Python 3 | [README](job-search-crm/README.md) |
| [linkedin-outbound](linkedin-outbound/) | Complete LinkedIn SDR operating team: onboarding, sender voice calibration, lead qualification, 31 buying-signal types, evidence scoring, personalised drafts, reply handling and campaign retrospectives. All LinkedIn sends remain human-controlled. | Sales Navigator or authorised CRM export · Python 3 · Claude Code / Agent Skills | [README](linkedin-outbound/README.md) |
| [signal-engine](signal-engine/) | A daily, draft-only team of eight agent roles: finds accounts with fresh buying signals, screens out customers and recent contacts, writes and scores a first email and LinkedIn message, drafts weekly LinkedIn posts from sales calls, checks which companies AI assistants name for your buyers' questions, and drafts every follow-up. A person approves and sends everything. | Any agent app with scheduled tasks · Notion, Airtable or a sheet · a mailbox for drafts · Python 3 | [README](signal-engine/README.md) |
| [campaign-dashboard](campaign-dashboard/) | One read-only page that shows whether live campaigns are working: pipeline, meetings and wins per play, each play's lift against its holdout, send health against limits (bounces, replies, unsubscribes, spam complaints), failed runs and spend. A daily run flags any play that should pause. | CSV exports or a SQLite warehouse · Python 3 · optional Slack webhook | [README](campaign-dashboard/README.md) |
| [source-library](source-library/) | A checked list of 46 GTM Engineering sources, each tagged by stage, trust level, licence and vendor tie, with a script that catches duplicates and flags stale rows. Plus three tools built from what the sources teach: attribution models compared side by side, a signed-webhook self-test and rolling-window signal alerts. | Python 3 · Claude Code | [README](source-library/README.md) |
| [agent-teams](agent-teams/) | Nine shapes for a team of AI agents one company shares (chief of staff, outbound signal, LinkedIn content, inbox and replies, account-based, sales assistant, paid social, creators, two-person), and a check for their scheduled jobs: every job has a named owner, an approver for anything that writes, sends or spends, a spending cap and output that waits for review. A run log without contents and a morning report flag missed, failed, over-budget and broken hand-off jobs. | Any scheduler or agent app with scheduled tasks · Python 3 | [README](agent-teams/README.md) |
| [growth-plays](growth-plays/) | Seven growth plays on one page each (LinkedIn lead magnet with commenter tiers, account pages with the account's own numbers, a two-person content and outbound loop, video answers for AI search, paid social creative testing, a creator program priced against paid reach, a seasonal sale run), with checks that propose a verdict per ad, find empty funnel stages, hold a sale push that breaks its limits and price creator deals. Nothing changes a budget or posts by itself. | Ad and creator exports as CSV · Python 3 | [README](growth-plays/README.md) |

## How every module is built

- **A human approves** before anything reaches a real person.
- **A visible source of truth** sits between steps within each module (a CSV, Sheet, CRM table or database), so state and hand-offs can be inspected.
- **A manual fallback for every paid tool.**
- **Human approval gates** protect consequential actions. Some modules can run an already-approved sequence or a narrowly gated CRM update automatically; check each module's exact approval and stop rules before enabling it.
- **No real contact data, IDs or credentials** in this repo; job-search records live in the user's private Supabase project.
- **Agent Skills** in each module's `skills/` folder, designed for Claude Code and other compatible agents; each module documents its supported workflow.

## Disclaimer

These are reference implementations, provided as is under GPL-3.0 with no warranty. They are not legal advice, and you are responsible for complying with email, data-protection and platform rules (such as LinkedIn's User Agreement) where you operate. AI output can be wrong, so keep the human review steps. Not affiliated with or endorsed by any tool vendor named here. Each module's README has its full disclaimers and testing status.

## Licence

GPL-3.0. See [LICENSE](LICENSE).
