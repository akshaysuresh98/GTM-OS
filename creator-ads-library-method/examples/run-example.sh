#!/usr/bin/env bash
# Checks this team's starting job list: named owners, approvers where needed, caps on paid jobs,
# output that waits for review and sound hand-offs. Python 3, standard library only, no network.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/../.."
python3 "$ROOT/agent-teams/skills/agent-teams/scripts/schedule_check.py" lint --jobs "$HERE/../skills/creator-ads-library-method/templates/jobs.csv"
