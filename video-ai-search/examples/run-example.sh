#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/video-ai-search" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 0 python3 scripts/answer_share.py template examples/buyer-questions.txt --runs 3 --engines chatgpt,perplexity --out /dev/null
run 0 python3 scripts/answer_share.py report examples/answer-runs.csv --us Tallowmere --competitors "Kestrel Spend,Arbolt" --previous examples/answer-runs-last-week.csv
