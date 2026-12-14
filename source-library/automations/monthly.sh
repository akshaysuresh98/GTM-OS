#!/usr/bin/env bash
# Lists sources due for a recheck. Exit 3 = something is due, 0 = nothing due, 1 = the list has problems.
here="$(cd "$(dirname "$0")" && pwd)"
S="$here/../skills/source-library/scripts/source_check.py"
python3 -I "$S" validate || exit 1
python3 -I "$S" due
