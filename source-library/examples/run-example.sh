#!/usr/bin/env bash
# Runs every check in this module on made-up data. Python 3, standard library only.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
S="$here/../skills/source-library/scripts"
D="$here/data"
CD="$here/../../campaign-dashboard/examples/data"
fail=0
run() { echo; echo "== $1"; shift; "$@" || fail=1; }
run "Source library: columns, duplicates, allowed values" python3 -I "$S/source_check.py" validate
echo; echo "== Source library: what needs a fresh look (exit 3 means something is due)"
python3 -I "$S/source_check.py" due; echo "exit code $?"
run "Signed webhooks: five-case self-test" python3 -I "$S/webhook_check.py" selftest
run "Rolling-window signal alerts" python3 -I "$S/window_alert.py" "$D/pricing-visits.csv" --targets "$D/target-accounts.txt" --compare-calendar
if [ -f "$CD/touches.csv" ]; then
  run "Attribution models side by side" python3 -I "$S/attribution.py" "$CD/touches.csv" "$CD/deals.csv" --account-col company_domain --date-col occurred_at
fi
exit $fail
