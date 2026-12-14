# Automations

## Monthly source check

`monthly.sh` lists the sources due for a fresh look. It exits with code 3 when something is due and 0 when nothing is, so cron, GitHub Actions, n8n, Make or a scheduled agent task can flag it.

```bash
# cron: 09:00 on the 1st of each month
0 9 1 * * bash /path/to/GTM-OS/source-library/automations/monthly.sh >> source-check.log 2>&1
```

It only reads `sources.csv`. A person opens each due source, updates `last_checked`, `status` and `notes`, and runs `validate`.
