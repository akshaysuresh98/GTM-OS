#!/usr/bin/env bash
# Wednesday: turn this week's AI answer run sheet into a report and flag questions where a competitor wins.
# Usage: US="Your Co" COMPETITORS="A,B" bash weekly-answers.sh runs.csv [last-week.csv]
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
AS="$HERE/../skills/signal-engine/scripts/answer_share.py"
: "${US:?set US to your company name}"; : "${COMPETITORS:=}"; : "${OUT_DIR:=runs}"; : "${NOTIFY_SEND:=0}"
RUNS="${1:?give the run sheet}"; PREV="${2:-}"
TODAY="${TODAY:-$(date +%F)}"; mkdir -p "$OUT_DIR"
ARGS=(--us "$US"); [ -n "$COMPETITORS" ] && ARGS+=(--competitors "$COMPETITORS"); [ -n "$PREV" ] && ARGS+=(--previous "$PREV")
python3 "$AS" report "$RUNS" "${ARGS[@]}" --out "$OUT_DIR/answer-share-$TODAY.md"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
python3 "$HERE/notify.py" "$OUT_DIR/answer-share-$TODAY.md" --title "AI answer share, $TODAY" "${SEND[@]}"
