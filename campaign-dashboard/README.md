# Campaign dashboard

One page that tells a GTM team whether its live campaigns are working, built from the exports you already have.

**Is it making money?** Sourced pipeline, meetings and wins per play, and each play's meeting rate next to its holdout group, with a verdict that says "Too early to call" until the numbers can bear it.

**Is each campaign healthy?** Sends, bounces, replies, positive replies, unsubscribes and spam complaints per play, each marked Healthy, Watch, Stop or Too few sends against limits you set.

**Is the system working?** Failed runs, spend against budget, changes waiting for approval, data freshness and the size of your suppression list.

> Please read the [Disclaimer](#disclaimer) before using this with real data.

## Try it in two minutes

Python 3, standard library only.

```bash
bash campaign-dashboard/examples/run-example.sh
```

It builds the page for a made-up company from the CSVs in `examples/data/` and writes `examples/out/dashboard.html`. Open it in any browser; it works offline, in light and dark mode, and on a phone. The second check exits with code 2 on purpose: one sample play has spam complaints over the limit, which is how a scheduled job would catch it.

## Use it with your data

Export to one folder: `touches.csv` (required), and if you have them `deals.csv`, `runs.csv` and `assignments.csv` (column lists at the top of the script). Then:

```bash
D=campaign-dashboard/skills/campaign-dashboard/scripts/dashboard.py
python3 $D build --csv-dir exports/ --client "Your company" --budget-usd 500 --out dashboard.html
python3 $D config --out dashboard.json      # edit the limits, then add --config dashboard.json
```

Everything is read-only: the script opens your data, writes one HTML page and, if you ask, a JSON summary. It never touches your CRM or sequencer. Every touch, meeting and opportunity needs a `play_id` for the page to credit the right play, and a holdout group for the lift verdict to mean anything.

Or install the skill and ask your agent: *"Build the campaign dashboard from these exports."* See [skills/README.md](skills/README.md).

Works well with [signal-engine](../signal-engine/) and [linkedin-outbound](../linkedin-outbound/), whose logs give the touches, and [deal-desk](../deal-desk/), which reads the same opportunities.

## Automations

A daily rebuild that posts a short note to your own Slack when a play hits Stop or a run fails. Runs from cron, GitHub Actions, n8n, Make, Zapier or a scheduled agent task. See [automations/README.md](automations/README.md).

## Disclaimer

Provided as is under GPL-3.0, with no warranty. All example companies and numbers are made up. The default bounce and unsubscribe limits are starting points, not industry rules; the spam complaint limits follow mailbox providers' published sender guidance, which can change, so check it where you send. The page holds your pipeline data: keep it private. Not affiliated with or endorsed by any tool vendor.
