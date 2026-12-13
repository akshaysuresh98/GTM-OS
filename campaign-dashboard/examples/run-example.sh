#!/usr/bin/env bash
# Builds the dashboard for a made-up company (Tallowmere Analytics) from the CSVs in examples/data.
# Read-only; writes to examples/out (safe to delete). The stop gate exits 2 on purpose: one play
# in the sample has spam complaints over the limit, and that is how a scheduled job would see it.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DASH="$HERE/../skills/campaign-dashboard/scripts/dashboard.py"
mkdir -p "$HERE/out"
python3 "$DASH" build --csv-dir "$HERE/data" --play-names "$HERE/data/play-names.csv" \
  --client "Tallowmere Analytics" --as-of 2026-12-11 --budget-usd 200 \
  --out "$HERE/out/dashboard.html" --json "$HERE/out/summary.json"
echo "(open examples/out/dashboard.html in a browser)"
echo "=== stop gate ==="
python3 "$DASH" build --csv-dir "$HERE/data" --as-of 2026-12-11 --out "$HERE/out/gate.html" --fail-on stop > /dev/null
echo "(exit $?: 2 means a play should pause)"
