#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/lead-magnet-machine" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/content_numbers.py outliers --items examples/niche-posts.csv --x 3 --days 30 --min-accounts 1 --today 2026-12-21
run 0 python3 scripts/draft_gate.py check examples/post.txt --type post --proof examples/proof.md
run 0 python3 scripts/draft_gate.py check examples/dm-tier1.txt --type reply --proof examples/proof.md
run 0 python3 scripts/slop_check.py examples/post.txt
