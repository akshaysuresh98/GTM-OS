#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/sales-cycle-desk" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/deal_risk.py risk examples/open-deals.csv --today 2026-12-12
run 0 python3 scripts/deal_risk.py brief examples/open-deals.csv --target 150000 --today 2026-12-12
run 0 python3 scripts/draft_gate.py check examples/first-email.txt --type first-email --proof examples/proof.md
