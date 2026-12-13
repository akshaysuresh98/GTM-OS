# Automations

One scheduled run rebuilds the dashboard and tells your team when something needs a look.

| When | Run | What it does | Who acts |
|---|---|---|---|
| Daily, before the team starts | `daily.sh` | Rebuilds `out/dashboard.html` from the latest export, saves `summary.json`, and posts a short note to your own Slack when a play hits Stop or a run failed | The play owner decides whether to pause, fix or carry on |

**Never automated here:** pausing or editing a sequence, changing CRM records, emailing prospects or customers, and publishing the page anywhere public.

## Set up
1. Have your sequencer, CRM and workflow tool export to one private folder each day: `touches.csv` (required), and if you have them `deals.csv`, `runs.csv` and `assignments.csv`. Column lists are at the top of `../skills/campaign-dashboard/scripts/dashboard.py`.
2. `cp campaign-dashboard/automations/config.env.example campaign-dashboard/automations/config.env` and edit it.
3. Try it by hand: `bash campaign-dashboard/automations/daily.sh`. It posts nothing unless `NOTIFY_SEND=1` and `SLACK_WEBHOOK_URL` is set in your scheduler's secrets.
4. Schedule it with what you already have: cron, GitHub Actions, n8n, Make, Zapier or a scheduled agent task.

## Sharing the page
The page holds your pipeline and customer names. Share it only behind a login or a password (for example a private repo's Pages, a protected Vercel deployment or your intranet), never on an open link.
