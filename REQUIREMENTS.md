# What you need to run GTM-OS

Most of it needs an agent app and Python, and nothing to install.

## Software

| Part | Needs | Install |
|---|---|---|
| Every Python script | Python 3.11 or later (tested on 3.11 in CI and on 3.13) | nothing: standard library only |
| [job-search-crm](job-search-crm/) app | Node.js 22 and npm | `cd job-search-crm/app && npm ci`. Exact versions are in `package-lock.json` |
| [campaign-dashboard](campaign-dashboard/) on a DuckDB file | the `duckdb` Python package, optional | only if your warehouse is DuckDB. SQLite and CSV need nothing |
| The scheduled `.sh` runs | bash, and cron or any scheduler | nothing |
| The repo's own checks | versions pinned in [.github/requirements-ci.txt](.github/requirements-ci.txt) | `python3 -m pip install -r .github/requirements-ci.txt` |

A skill folder brings its own scripts, so copying one folder into `.claude/skills` is a full install. The two exceptions, investor-outreach and job-search-crm, use the folder around them.

## Keys and settings
Copy the `.example` file, fill in only what you use, and never commit the copy. Git ignores `.env`, `.env.*` and `config.env` everywhere in this repo. A Slack address lets anyone who has it post to your channel, so treat it as a key.

| Setting | Used by | Where it goes |
|---|---|---|
| `SLACK_WEBHOOK_URL` | the daily and weekly runs of [signal-engine](signal-engine/automations/), [linkedin-outbound](linkedin-outbound/automations/), [campaign-dashboard](campaign-dashboard/automations/), [deal-desk](deal-desk/automations/) and [company-brain](company-brain/automations/), and `jobsearch.py` | your scheduler's secrets, never `config.env` |
| paths, caps and limits | the same five runs | each module's `automations/config.env.example`, copied to `config.env` |
| `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` | the job-search-crm app on Supabase | [app/.env.example](job-search-crm/app/.env.example), copied to `.env.local`. Only ever the anon key |
| `GTM_STORE`, `SUPABASE_URL`, `SUPABASE_KEY` | agency-gtm-os with records in Supabase | [env.example](agency-gtm-os/skills/agency-gtm-os/templates/workspace/env.example), copied to `.env`. Leave them out to keep records in a local file |
| `GTM_DB` | agency-gtm-os, to keep its local records file somewhere else | the same `.env` |
| `INSTANTLY_API_KEY_CLIENT`, `LEMLIST_API_KEY_CLIENT`, `SMARTLEAD_API_KEY_CLIENT` | agency-gtm-os, to read campaign numbers. `CLIENT` is the client's folder name in capitals | the same `.env`, with read access only where the tool offers it |
| Clay, Make, Zoho Mail and CRM sign-ins | [investor-outreach](investor-outreach/) | inside those tools. No key goes in a file |

## Tools with their own price and terms
None of these is part of GTM-OS or covered by its licence. Each has its own terms, and its own rules on what you may export and store. Read on 28 December 2026 on each company's own page. Plans change, so check before you count on one.

| Tool | Used by | Free to start? | Without it |
|---|---|---|---|
| Claude Code or another agent app | every skill | depends on the app | follow the playbooks by hand and run the scripts yourself |
| [Clay](https://www.clay.com/pricing) | investor-outreach, and optional in agency-gtm-os | free plan with a small monthly allowance, then paid | the prompts in any AI chat, and a sheet |
| [Make](https://www.make.com/pricing) | investor-outreach | free plan, 1,000 credits a month | a mail merge add-on or Apps Script |
| [Zoho Mail](https://www.zoho.com/mail/zohomail-pricing.html), or Gmail or Outlook | investor-outreach | free plan for up to 5 users in some regions, without IMAP | any mailbox your scheduler can connect to |
| [LinkedIn Sales Navigator](https://business.linkedin.com/sell/sales-navigator/compare-plans) | linkedin-outbound | trial only, then paid | your CRM, or a list you make by hand |
| [Instantly](https://instantly.ai/pricing.md) | agency-gtm-os | 14-day trial, then paid | export the numbers as CSV from the tool you do use |
| [Smartlead](https://www.smartlead.ai/faq/smartlead-pricing) | agency-gtm-os | 14-day trial, then paid. Reading numbers by API needs the Pro plan | the same |
| [Lemlist](http://help.lemlist.com/en/articles/6643849-lemlist-plans-how-to-choose-the-right-one) | agency-gtm-os | 14-day trial on one plan, then paid | the same |
| [EmailBison](https://emailbison.com/pricing) | agency-gtm-os | paid, no trial on its page | the same |
| [Supabase](https://supabase.com/pricing) | job-search-crm, agency-gtm-os, both optional | free plan. [Free projects pause](https://supabase.com/kb/faqs/platform/free-project-pausing) after about a week without use | records in a file on your computer, which is the default |
| [Vercel](https://vercel.com/legal/terms) | job-search-crm, optional | free Hobby plan, for personal and non-commercial use only | run the app on your computer |
| Slack | the daily runs, optional | incoming webhooks for your own workspace | read `summary.txt` in the run folder |
