#!/bin/sh
set -e

if [ "${ENVIRONMENT:-development}" = "production" ]; then
  echo "Running database migrations..."
  alembic upgrade head
  echo "Seeding curriculum..."
  python -m app.seed
fi

exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
