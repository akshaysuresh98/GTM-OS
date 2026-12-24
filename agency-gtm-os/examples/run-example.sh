#!/usr/bin/env bash
# One made-up client from a raw list to the weekly numbers, on sample files. No network, nothing is sent.
# Records go in a temporary folder, deleted at the end. Some steps stop on purpose; those lines say so.
set -uo pipefail
SKILL="$(cd "$(dirname "$0")/../skills/agency-gtm-os" && pwd)"
S="$SKILL/scripts"; E="$SKILL/examples"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
unset GTM_STORE GTM_DB
run() { want="$1"; shift; echo; echo "--- ${*//$SKILL\//}"; "$@" | tee "$WORK/last.txt"; got=${PIPESTATUS[0]}
        [ "$got" -eq "$want" ] || { echo "exit $got, expected $want"; exit 1; }; }
# Preview, then the same command with the code it printed. In real use a person says yes in between.
agree() { run 1 "$@"; code="$(sed -n 's/.*--yes \([0-9a-f]\{8\}\)$/\1/p' "$WORK/last.txt")"; run 0 "$@" --yes "$code"; }

echo "=== a workspace and a client folder ==="
run 0 python3 "$S/workspace.py" start "$WORK/desk"
run 0 python3 "$S/workspace.py" client "$WORK/desk" "Tallowmere"
cd "$WORK/desk" || exit 1
echo; echo "=== score, merge, match, check ==="
run 0 python3 "$S/score_companies.py" "$E/companies.csv" --model "$E/scoring-model.json" --out scored.csv
run 0 python3 "$S/list_clean.py" combine "$E/contacts-apollo.csv" "$E/contacts-clay.csv" --out people.csv
run 0 python3 "$S/list_clean.py" match people.csv --companies scored.csv --tiers T1,T2 --out matched.csv
run 0 python3 "$S/list_clean.py" ready matched.csv --never-contact "$E/never-contact.csv" --cap 2 --out ready.csv --dropped dropped.csv
echo; echo "=== records: shown first, written with the code ==="
agree python3 "$S/gtm_db.py" add-client "Tallowmere" --offer "Finds contract notice dates" --approver "Sam"
agree python3 "$S/gtm_load.py" companies scored.csv --client Tallowmere --list "January companies"
agree python3 "$S/gtm_load.py" contacts ready.csv --client Tallowmere --list "January people"
run 0 python3 "$S/gtm_load.py" contacts ready.csv --client Tallowmere --list "The same file again"
echo; echo "=== the emails ==="
run 0 python3 "$S/draft_gate.py" check "$E/email-1.txt" --type first-email --proof "$E/proof.md"
run 0 python3 "$S/draft_gate.py" check "$E/email-2.txt" --type follow-up --proof "$E/proof.md"
echo; echo "=== two weeks of numbers (exit 1: two campaigns need a look) ==="
run 0 python3 "$S/campaign_numbers.py" add "$E/numbers-week-1.csv" --client tallowmere --platform emailbison --date 2027-01-11
run 0 python3 "$S/campaign_numbers.py" add "$E/numbers-week-2.csv" --client tallowmere --platform emailbison --date 2027-01-18
run 1 python3 "$S/campaign_numbers.py" trend --client tallowmere
agree python3 "$S/gtm_db.py" log-lesson --client tallowmere --category angle --label "A site bought this year" \
  --lesson "Naming it in line one gets replies" --contacted 320 --replies 31 --positive-replies 17
run 0 python3 "$S/gtm_db.py" client tallowmere
