#!/usr/bin/env bash
# Runs every growth check on made-up ads, pages, a launch plan, short videos, buyer quotes,
# campaign history and two made-up creators.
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
echo "--- where each ad's funnel breaks ---"
python3 "$S/ad_decision.py" funnel --ads "$D/ads-funnel.csv"
echo "--- the three most expensive leaks ---"
python3 "$S/ad_decision.py" memo --results "$D/ads-results.csv" --target-cpa 40 --spend-gate 80 --plan 600 --spend-to-date 730
echo "--- angles wearing out (expect exit 1) ---"
python3 "$S/ad_decision.py" fading --weekly "$D/ads-weekly.csv"; echo "exit $?"
echo "--- landing pages against awareness (expect exit 1) ---"
python3 "$S/ad_decision.py" pages --pages "$D/lp-pages.csv"; echo "exit $?"
echo "--- launch plan check: a plan with problems (expect exit 1), then a clean one ---"
python3 "$S/ad_launch_check.py" --plan "$D/launch-plan.csv" --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30; echo "exit $?"
python3 "$S/ad_launch_check.py" --plan "$D/launch-plan-ok.csv" --campaign-budget 150 --naming 'TEST-Q1_AS\d+_[a-z]+_[vs]\d+' --now 2026-12-21T12:00:00+05:30
echo "--- short video: outliers, calls, angles, posting plan (plan expects exit 1) ---"
python3 "$S/content_numbers.py" outliers --items "$D/video-items.csv" --today 2026-12-21
python3 "$S/content_numbers.py" calls --items "$D/video-calls.csv"
python3 "$S/content_numbers.py" angles --quotes "$D/angle-quotes.csv"
python3 "$S/content_numbers.py" matrix --plan "$D/ugc-plan.csv" --accounts "$D/ugc-accounts.csv"; echo "exit $?"
echo "--- this campaign against your own history (expect exit 1) ---"
python3 "$S/own_history.py" rate --history "$D/campaigns-history.csv" --current "$D/campaigns-now.csv"; echo "exit $?"
exit 0
