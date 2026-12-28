#!/usr/bin/env bash
# Runs every check in the skill on made-up sample files. Python 3, standard library only, no network;
# nothing is sent or changed. Some samples are meant to be flagged; those lines say so.
set -uo pipefail
cd "$(dirname "$0")/../skills/seo-ai-search-desk" || exit 1
run() { want="$1"; shift; echo; echo "--- $*"; "$@"; got=$?; [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
run 0 python3 scripts/schedule_check.py lint --jobs templates/jobs.csv
run 1 python3 scripts/seo_checks.py robots --robots examples/robots.txt
run 1 python3 scripts/seo_checks.py decay --pages examples/seo-pages.csv
run 1 python3 scripts/seo_checks.py ctr --pages examples/seo-pages.csv
run 1 python3 scripts/seo_checks.py cannibal --pairs examples/seo-pairs.csv
run 0 python3 scripts/seo_checks.py clusters --serps examples/seo-serps.csv
run 1 python3 scripts/seo_checks.py titles --crawl examples/seo-crawl.csv
run 1 python3 scripts/seo_checks.py linkgap --links examples/seo-links.csv --us tallowmere.example --competitors kestrel.example,arbolt.example
run 0 python3 scripts/answer_share.py report examples/answer-runs.csv --us Tallowmere --competitors "Kestrel Spend,Arbolt" --previous examples/answer-runs-last-week.csv
