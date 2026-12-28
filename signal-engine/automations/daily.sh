#!/usr/bin/env bash
# Morning run: screen candidates -> (optional agent: research, write, clean) -> gate every draft -> summary.
# Nothing is sent. Drafts wait on the board for a person.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
S="$HERE/../skills/signal-engine/scripts"
CONFIG="${CONFIG:-$HERE/config.env}"
[ -f "$CONFIG" ] && set -a && . "$CONFIG" && set +a
: "${CANDIDATES:?set CANDIDATES in config.env}"; : "${OUT_DIR:=runs}" "${MAX_ACCOUNTS:=5}" "${HOLDOUT:=0.15}"
: "${COOLDOWN_DAYS:=90}" "${PLAY_ID:=P-signal-engine}" "${AGENT:=}" "${NOTIFY_SEND:=0}" "${PROOF:=}" "${ANSWERS:=gtm-answers/signal-engine.json}"
TODAY="${TODAY:-$(date +%F)}"; RUN="$OUT_DIR/$TODAY"; mkdir -p "$RUN/drafts"
SEND=(); [ "$NOTIFY_SEND" = "1" ] && SEND=(--send)
# A list that is missing or can't be read: nobody is worked today, and the summary says why.
stop() {
  { echo "Stopped before today's accounts."; tail -3 "$RUN/screen-log.txt"; } | tee "$RUN/summary.txt"
  python3 "$HERE/notify.py" "$RUN/summary.txt" --title "Signal engine for $TODAY: stopped" "${SEND[@]}"; exit 2
}
OPT=(--exclusions "${EXCLUSIONS:-}")
[ -n "${WORKED:-}" ] && OPT+=(--worked "$WORKED")
[ -n "${CONTACTED:-}" ] && OPT+=(--contacted "$CONTACTED")
for f in "${WORKED:-}" "${CONTACTED:-}"; do
  [ -z "$f" ] || [ -f "$f" ] || { echo "$f is set in config.env but isn't there. Export it, or clear the setting." > "$RUN/screen-log.txt"; stop; }
done
python3 "$S/signal_queue.py" screen "$CANDIDATES" --today "$TODAY" "${OPT[@]}" --max "$MAX_ACCOUNTS" \
  --holdout "$HOLDOUT" --cooldown "$COOLDOWN_DAYS" --play-id "$PLAY_ID" --out "$RUN/today.csv" 2> "$RUN/screen-log.txt" || stop
cat "$RUN/screen-log.txt"

OPEN=""
if [ -n "$AGENT" ] && ! python3 "$S/ask_first.py" --scheduled --answers "$ANSWERS" > "$RUN/questions.txt" 2>&1; then
  # Nobody is here to answer: the agent doesn't run on a guess. The queue above is still ready.
  OPEN="Opening questions still open, so no drafts today. See $RUN/questions.txt"; AGENT=""; echo "$OPEN"
fi
if [ -n "$AGENT" ]; then
  # The agent researches the work-group rows and writes one draft per file into $RUN/drafts/.
  # Give it read access to the web and the context files and write access to $RUN only.
  sed "s|\${RUN_DIR}|$RUN|g" "$HERE/prompts/morning.md" | $AGENT > "$RUN/agent-log.txt" 2>&1 || echo "agent failed; see $RUN/agent-log.txt"
fi
P=(); [ -n "$PROOF" ] && [ -f "$PROOF" ] && P=(--proof "$PROOF")
: > "$RUN/gate.txt"; blocked=0; checked=0
for f in "$RUN"/drafts/*.txt; do
  [ -e "$f" ] || continue
  case "$f" in *linkedin*) t=linkedin;; *post*) t=post;; *follow*) t=follow-up;; *) t=first-email;; esac
  checked=$((checked+1))
  python3 "$S/draft_gate.py" check "$f" --type "$t" "${P[@]}" >> "$RUN/gate.txt" 2>&1 || blocked=$((blocked+1))
done
{ head -1 "$RUN/screen-log.txt"; [ -n "$OPEN" ] && echo "$OPEN"; echo "drafts checked: $checked, blocked for a person: $blocked"
  echo "Review on the board, then approve or send back."; } > "$RUN/summary.txt"
python3 "$HERE/notify.py" "$RUN/summary.txt" --title "Signal engine for $TODAY" "${SEND[@]}"
