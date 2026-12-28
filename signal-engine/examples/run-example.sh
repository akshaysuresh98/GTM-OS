#!/usr/bin/env bash
# Screens 13 made-up candidates, gates two drafts (one passes, one is blocked on purpose), scores a draft
# three ways, checks the gate against human scores, and builds an AI answer share report.
# No network access, nothing is sent. Writes to ./out (safe to delete).
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S="$HERE/../skills/signal-engine/scripts"
mkdir -p "$HERE/out"; cd "$HERE"
GOOD='{"trigger":18,"fit":16,"voice":12,"ask":14,"proof":9}'; WEAK='{"trigger":12,"fit":12,"voice":10,"ask":12,"proof":6}'
echo "=== screen today's accounts ==="
python3 "$S/signal_queue.py" screen candidates.csv --today 2026-12-14 --worked accounts.csv \
  --exclusions exclusions.csv --contacted contacted.csv --max 5 --holdout 0.15 --out out/today.csv
cat out/today.csv
echo; echo "=== which lists of companies are worth copying from? (one is unchecked, two are dropped on purpose) ==="
python3 "$S/lead_sources.py" rate lead-sources.csv --today 2026-12-28; echo "(exit $?)"
echo; echo "=== check a good draft ==="
python3 "$S/draft_gate.py" check draft-good.txt --type first-email --proof proof.md; echo "(exit $?)"
echo; echo "=== check a weak draft (blocked on purpose) ==="
python3 "$S/draft_gate.py" check draft-weak.txt --type first-email --proof proof.md; echo "(exit $?; 2 means a person must look)"
echo; echo "=== score: ready, rewrite, needs a person ==="
python3 "$S/draft_gate.py" score draft-good.txt --type first-email --proof proof.md --judge "$GOOD"; echo "(exit $?)"
python3 "$S/draft_gate.py" score draft-good.txt --type first-email --proof proof.md --judge "$WEAK" --rewrites 1; echo "(exit $?)"
python3 "$S/draft_gate.py" score draft-good.txt --type first-email --proof proof.md --judge "$WEAK" --rewrites 2; echo "(exit $?)"
echo; echo "=== does the gate agree with a person? ==="
python3 "$S/draft_gate.py" calibrate gate-vs-human.csv; echo "(exit $?)"
echo; echo "=== AI answer share ==="
python3 "$S/answer_share.py" template buyer-questions.txt --runs 3 --engines chatgpt,perplexity --out out/blank-run-sheet.csv
python3 "$S/answer_share.py" report answer-runs.csv --us Tallowmere --competitors "Kestrel Spend,Arbolt" \
  --previous answer-runs-last-week.csv --out out/answer-share.md
cat out/answer-share.md
