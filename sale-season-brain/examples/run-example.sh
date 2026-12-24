#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/sale-season-brain" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 1 python3 scripts/brain_scaffold.py check --kind sale-season --dir templates/brain
run 0 python3 scripts/ad_decision.py guard --mer 3.1 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 900 --stock-min 250
run 1 python3 scripts/ad_decision.py guard --mer 2.8 --mer-floor 3.0 --cac 52 --cac-target 55 --stock 180 --stock-min 250
