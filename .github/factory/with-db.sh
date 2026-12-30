#!/bin/sh
# Runs a command against two throwaway, freshly seeded and masked databases.
# Separate compose project, ports and fake credentials: your .env data is never touched.
set -eu

export SOURCE_USER=app SOURCE_PASSWORD=factory_only SOURCE_DB=produzione SOURCE_PORT=55433
export TARGET_USER=app TARGET_PASSWORD=factory_only TARGET_DB=analytics TARGET_PORT=55434
MASKING_KEY=$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')
export MASKING_KEY

compose() { docker compose -p masking-factory "$@"; }
trap 'compose down -v >/dev/null 2>&1 || true' EXIT

compose down -v >/dev/null 2>&1
compose up -d --quiet-pull

for db in db_source db_target; do
  tries=0
  until compose exec -T "$db" pg_isready -q -h 127.0.0.1; do
    tries=$((tries + 1))
    [ "$tries" -lt 60 ] || { echo "$db not ready" >&2; exit 1; }
    sleep 1
  done
done

.venv/bin/python scripts/seed.py
compose exec -T db_source pg_dump -U app --schema-only produzione \
  | compose exec -T db_target psql -q -v ON_ERROR_STOP=1 -U app -d analytics >/dev/null
.venv/bin/python -m scripts.pipeline

"$@"
