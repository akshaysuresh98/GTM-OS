---
description: Load a CSV of companies or contacts into the records, after a preview
argument-hint: path to the CSV
---
Load the `agency-gtm-os` skill. The file is: $ARGUMENTS

1. Ask for what isn't clear: which client, companies or contacts, a name for this list, and where it came from.
2. Run the skill's `gtm_load.py` without a code. It writes nothing.
3. Show the person which columns were recognised, what is kept as extras, the samples and the row counts. Ask if this should go in.
4. Only after their yes to that preview, run it again with the code it printed. If the code no longer fits, show the new preview and ask again.
5. Say how many rows went in and how many were skipped.
