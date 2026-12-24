#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/creator-program-method" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 1 python3 scripts/creator_price.py --paid-cpm 12 --creators examples/creators.csv
run 1 python3 scripts/ecom_numbers.py affiliates --creators examples/ecom-affiliates.csv
run 0 python3 scripts/content_numbers.py outliers --items examples/video-items.csv --today 2026-12-21
