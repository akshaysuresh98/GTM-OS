#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/sale-season-ad-team" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30
run 0 python3 scripts/ad_decision.py funnel --ads examples/ads-funnel.csv
run 0 python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80 --stable-days 3
run 1 python3 scripts/ad_decision.py guard --mer 2.9 --mer-floor 3.0 --cac 31 --cac-target 30 --stock 120 --stock-min 200
