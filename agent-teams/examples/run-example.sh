#!/usr/bin/env bash
# Checks a job list with problems, then a clean one, logs a week of made-up runs and reads the report.
# Writes to ./out (safe to delete). Python 3, standard library only, no network.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S="$HERE/../skills/agent-teams/scripts/schedule_check.py"
OUT="$HERE/out"; rm -rf "$OUT"; mkdir -p "$OUT"
echo "--- a job list with problems (expect 5) ---"
python3 "$S" lint --jobs "$HERE/jobs-with-problems.csv"
echo "--- the fixed list ---"
python3 "$S" lint --jobs "$HERE/jobs.csv"
L="$OUT/runs.jsonl"
python3 "$S" log --log "$L" --job "Morning brief" --exit 0 --ts 2026-03-02T07:00:00+00:00 >/dev/null
python3 "$S" log --log "$L" --job "Competitor watch" --exit 1 --ts 2026-03-02T08:00:00+00:00 >/dev/null
python3 "$S" log --log "$L" --job "Brain refresh" --exit 0 --ts 2026-03-02T09:00:00+00:00 >/dev/null
python3 "$S" log --log "$L" --job "Paid enrichment" --exit 0 --cost 31.5 --ts 2026-03-03T08:00:00+00:00 >/dev/null
python3 "$S" log --log "$L" --job "Reply desk check" --exit 0 --ts 2026-03-04T09:00:00+00:00 >/dev/null
python3 "$S" log --log "$L" --job "Morning brief" --exit 0 --ts 2026-03-05T07:00:00+00:00 >/dev/null
echo "--- morning report for 2026-03-06 ---"
python3 "$S" report --log "$L" --jobs "$HERE/jobs.csv" --today 2026-03-06
echo "(the report flags the failed watch, the brain refresh that ran on its bad output, and the paid run over its cap)"
exit 0
