#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/linkedin-lead-gen-team" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/draft_gate.py check examples/invite-note.txt --type note
run 0 python3 scripts/draft_gate.py check examples/first-message.txt --type linkedin --max-chars 600 --proof examples/proof.md
run 0 python3 scripts/slop_check.py examples/first-message.txt
run 1 python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv
