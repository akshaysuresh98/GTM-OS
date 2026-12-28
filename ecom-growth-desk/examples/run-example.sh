#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/ecom-growth-desk" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/ecom_numbers.py clean --gross 120000 --tax 18000 --discounts 9000 --returns 6000 --ad-spend 30000
run 1 python3 scripts/ecom_numbers.py margin --periods examples/ecom-periods.csv
run 1 python3 scripts/ecom_numbers.py tiers --days examples/ecom-days.csv --tiers examples/ecom-tiers.csv --current 2
run 1 python3 scripts/ecom_numbers.py concentration --launches examples/ecom-launches.csv
run 1 python3 scripts/ecom_numbers.py rpv --test examples/ecom-test.csv
run 1 python3 scripts/ad_checks.py words examples/ad-copy.txt
run 1 python3 scripts/ad_checks.py account --settings examples/account-settings.csv --platform-purchases 131 --store-orders 100
run 0 python3 scripts/ad_decision.py verdict --results examples/ads-results.csv --target-cpa 40 --spend-gate 80
run 0 python3 scripts/ad_launch_check.py --plan examples/launch-plan.csv --campaign-budget 150 --now 2026-12-21T12:00:00+05:30
