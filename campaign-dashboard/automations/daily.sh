#!/usr/bin/env bash
# Daily dashboard refresh: rebuild the page from the latest export, then post a short summary to your
# own Slack if a play should pause or a run failed. Read-only on your data; it sends nothing to prospects.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/config.env" ] || { echo "copy config.env.example to config.env first"; exit 1; }
. "$HERE/config.env"
DASH="$HERE/../skills/campaign-dashboard/scripts/dashboard.py"
mkdir -p "$OUT_DIR"
SRC=(--csv-dir "$CSV_DIR"); [ -n "${WAREHOUSE:-}" ] && SRC=("$WAREHOUSE")
python3 "$DASH" build "${SRC[@]}" --client "$CLIENT" --days "$DAYS" --budget-usd "$BUDGET_USD" \
  --out "$OUT_DIR/dashboard.html" --json "$OUT_DIR/summary.json" --fail-on stop > "$OUT_DIR/summary.txt"
code=$?
cat "$OUT_DIR/summary.txt"
if [ "$code" = 2 ] || grep -q "[1-9][0-9]* failed runs" "$OUT_DIR/summary.txt"; then
  SEND=(); [ "${NOTIFY_SEND:-0}" = 1 ] && SEND=(--send)
  python3 "$HERE/notify.py" "$OUT_DIR/summary.txt" --title "Campaign dashboard: something needs a look" "${SEND[@]}"
fi
exit $code
