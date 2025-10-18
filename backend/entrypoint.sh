#!/bin/bash
set -e

# Only wait for PostgreSQL if POSTGRES_USER is set
if [ ! -z "$POSTGRES_USER" ]; then
  echo "Waiting for PostgreSQL to be ready..."
  until PGPASSWORD=$POSTGRES_PASSWORD psql -h "postgres" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c '\q' 2>/dev/null; do
    >&2 echo "PostgreSQL is unavailable - sleeping"
    sleep 1
  done

  echo "PostgreSQL is up - initializing database"
  python init_db.py
fi

echo "Starting application"
exec "$@"
