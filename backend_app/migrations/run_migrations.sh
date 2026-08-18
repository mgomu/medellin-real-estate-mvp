#!/bin/bash
# run_migrations.sh — Apply all migrations to a PostgreSQL database
# Usage: ./run_migrations.sh <host> <database> <user> [port]
#
# Example:
#   ./run_migrations.sh localhost real_estate_medellin postgres 5432

set -euo pipefail

HOST="${1:-localhost}"
DB="${2:-real_estate_medellin}"
USER="${3:-postgres}"
PORT="${4:-5432}"
DIR="$(cd "$(dirname "$0")/migrations" && pwd)"

echo "=== Migrating database: ${DB} @ ${HOST}:${PORT} as ${USER} ==="
echo ""

for f in \
    001_enable_extensions.sql \
    002_create_tables.sql \
    003_create_functions_and_triggers.sql \
    004_create_views.sql \
    005_seed_data.sql; do

    FILE="${DIR}/${f}"
    if [ ! -f "$FILE" ]; then
        echo "ERROR: Migration file not found: $FILE"
        exit 1
    fi

    echo ">>> Applying $f ..."
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -f "$FILE" --set ON_ERROR_STOP=on
    echo "    Done."
    echo ""
done

echo "=== All migrations applied successfully ==="
