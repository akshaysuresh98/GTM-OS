---
description: A weekly campaign report for one client, from read-only numbers
argument-hint: client name
---
Load the `agency-gtm-os` skill and read its `campaign-build` playbook, the section on learning. The client is: $ARGUMENTS

1. Get this week's numbers: `campaign_numbers.py pull` with the client's own key, or `campaign_numbers.py add` with a file the person exported. Never paste a key into the chat.
2. Run `campaign_numbers.py trend`. Read a sample of the real replies too: numbers say what, replies say why.
3. Write `clients/<client>/reports/<date>-weekly-report.md`: what happened per campaign, what worked, what didn't, and up to three changes with the reason for each. Say which campaigns are too small to judge.
4. Propose lessons to keep, with the counts behind them, as `gtm_db.py log-lesson` previews. Write one only after a yes.
5. Pausing, changing or scaling a campaign is the person's click in the sending tool.
