---
description: Check the workspace for private files and keys, then commit it here
---
Load the `agency-gtm-os` skill.

1. Run the skill's `workspace.py check .` and fix what it finds, with the person. Don't commit while it reports anything.
2. Show `git status` and a one-line commit message that names no client. Ask if that should be committed.
3. After their yes, commit. Don't push. If they ask for a push, show which repository and branch it goes to and whether that repository is private, then wait for a yes to exactly that.
4. Offer a work log line with `gtm_db.py log-session`, as a preview.
