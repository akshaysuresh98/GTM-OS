#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/linkedin-post-team" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 14 --min-accounts 1 --today 2026-12-21
run 0 python3 scripts/slop_check.py examples/draft.md
run 0 python3 scripts/content_numbers.py calls --items examples/post-tracker.csv
