#!/usr/bin/env sh
set -e

# Wait for DB readiness in docker-compose deployment.
if [ "${WAIT_FOR_DB:-1}" = "1" ]; then
  echo "Waiting for PostgreSQL..."
  until python - <<'PY'
import os
from sqlalchemy import create_engine, text

url = os.getenv("DATABASE_URL")
engine = create_engine(url)
with engine.connect() as conn:
    conn.execute(text("SELECT 1"))
print("db ok")
PY
  do
    sleep 2
  done
fi

echo "Applying migrations..."
alembic upgrade head

echo "Starting API..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
