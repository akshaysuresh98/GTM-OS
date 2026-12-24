#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/abm-account-desk" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 1 python3 scripts/account_engagement.py heat --events examples/abm-events.csv --today 2026-12-21
run 1 python3 scripts/account_engagement.py forwards --sent examples/abm-sent.csv --visits examples/abm-visits.csv
run 1 python3 scripts/account_engagement.py signals --acted examples/abm-acted.csv
run 0 python3 scripts/draft_gate.py check examples/touch-2-email.txt --type reply --proof examples/proof.md
run 0 python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
