#!/usr/bin/env bash
# Restaura el seed de TSS en un PostgreSQL local (Linux / macOS).
# Deja la base con las 2 encuestas cargadas (14 = 80 empleadores, 15 = 184 titulados)
# y los usuarios admin, lista para arrancar el backend.
#
# Uso:
#   ./restore.sh                                  # localhost, db=tss, user=postgres
#   DB_HOST=127.0.0.1 PORT=5432 DB_NAME=tss DB_USER=postgres ./restore.sh
#
# Requisitos: PostgreSQL 17 con psql/createdb en el PATH.
set -euo pipefail

DB_HOST="${DB_HOST:-localhost}"
PORT="${PORT:-5432}"
DB_NAME="${DB_NAME:-tss}"
DB_USER="${DB_USER:-postgres}"

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SEED="$DIR/tss_seed.sql"
[ -f "$SEED" ] || { echo "No se encontró tss_seed.sql junto a este script."; exit 1; }

echo "Creando base '$DB_NAME' (si no existe)..."
createdb -h "$DB_HOST" -p "$PORT" -U "$DB_USER" "$DB_NAME" 2>/dev/null || true

echo "Restaurando datos desde tss_seed.sql..."
psql -h "$DB_HOST" -p "$PORT" -U "$DB_USER" -d "$DB_NAME" -v ON_ERROR_STOP=1 -f "$SEED"

echo "Listo. Verificación de conteos:"
psql -h "$DB_HOST" -p "$PORT" -U "$DB_USER" -d "$DB_NAME" \
  -c "SELECT survey_id, COUNT(*) FROM submissions GROUP BY survey_id ORDER BY survey_id;"
