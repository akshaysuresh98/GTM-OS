#!/usr/bin/env bash
# Runs the migration tests against a throwaway local Postgres (never a real project).
# Usage: PGHOST=... PGPORT=... PGUSER=postgres ./run.sh   (needs createdb/psql on PATH)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
db="jobcrm_test_$$"
createdb "$db"
trap 'dropdb --if-exists "$db"' EXIT
run() { psql -X -q -v ON_ERROR_STOP=1 -d "$db" -f "$1" >/dev/null; }
run "$here/auth_stub.sql"
run "$here/../migrations/20261216090000_job_search_crm.sql"
run "$here/v1_0_seed.sql"
run "$here/../migrations/20261216150000_job_search_crm_v1_1.sql"
run "$here/../migrations/20261216150000_job_search_crm_v1_1.sql"   # safe to run twice
run "$here/v1_1_test.sql"
run "$here/../migrations/20261224100000_job_search_crm_v1_2.sql"
run "$here/../migrations/20261224100000_job_search_crm_v1_2.sql"
run "$here/v1_2_test.sql"
echo "All migration tests passed."
