#!/bin/sh
# Arranque del contenedor: aplica las migraciones pendientes y levanta la API.
set -e

alembic upgrade head

# Un solo proceso: SQLite no admite escrituras simultáneas desde varios.
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --proxy-headers \
    --forwarded-allow-ips "*"