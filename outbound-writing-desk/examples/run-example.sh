#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/outbound-writing-desk" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/campaign_shape.py check examples/campaign-plan.csv --people 140
run 1 python3 scripts/campaign_shape.py check examples/campaign-plan-weak.csv --people 260
run 0 python3 scripts/draft_gate.py check examples/head-email-1.txt --type first-email --proof examples/proof.md
run 0 python3 scripts/draft_gate.py check examples/head-email-2.txt --type follow-up --proof examples/proof.md
run 0 python3 scripts/slop_check.py examples/head-email-1.txt
run 1 python3 scripts/own_history.py rate --history examples/campaigns-history.csv --current examples/campaigns-now.csv
