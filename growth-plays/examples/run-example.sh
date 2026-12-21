#!/usr/bin/env bash
# Runs the three checks on made-up ads, a sale-day reading and two made-up creators.
# Prints only; changes nothing. Python 3, standard library only, no network.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S="$HERE/../skills/growth-plays/scripts"
D="$HERE/data"
echo "--- verdict per ad (target cost per result 40, spend gate 80) ---"
python3 "$S/ad_decision.py" verdict --results "$D/ads-results.csv" --target-cpa 40 --spend-gate 80
echo "--- ads per awareness stage ---"
python3 "$S/ad_decision.py" stages --ads "$D/ads-stages.csv"
echo "--- sale-day guard: a reading that holds the push (expect exit 1) ---"
python3 "$S/ad_decision.py" guard --mer 2.6 --mer-floor 3.0 --cac 61 --cac-target 55 --stock 180 --stock-min 250
echo "exit $?"
echo "--- sale-day guard: a reading that passes ---"
python3 "$S/ad_decision.py" guard --mer 3.4 --mer-floor 3.0 --cac 48 --cac-target 55 --stock 900 --stock-min 250
echo "--- creator prices against paid reach at a CPM of 12 (expect exit 1: one offer is far over) ---"
python3 "$S/creator_price.py" --paid-cpm 12 --creators "$D/creators.csv"
echo "exit $?"
exit 0
