---
description: Load everything about one client and say where things stand
argument-hint: client name
---
Load the `agency-gtm-os` skill. The client is: $ARGUMENTS

1. Read `clients/<client>/context.md`, then the newest file in `campaigns/`, `reports/` and `calls/`. If there is no such folder, list the ones there are and ask.
2. Run the skill's `gtm_db.py client <client>`. If the records don't know this client yet, say so and offer `add-client`.
3. Tell the person in a few lines: what the client does and who they sell to, what is done, what is running, what is stuck, and which blanks in context.md matter most.
4. Ask what they want to work on. Change nothing.
