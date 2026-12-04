#!/bin/sh
# Arranque del contenedor: aplica las migraciones pendientes y levanta la API.
set -e

alembic upgrade head

# Los campos calculados se recalculan con las fórmulas de esta versión.
python -m app.cli recalcular

# Un solo proceso: SQLite no admite escrituras simultáneas desde varios.
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --proxy-headers \
    --forwarded-allow-ips "*"