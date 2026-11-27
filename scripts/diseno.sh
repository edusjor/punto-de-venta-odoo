#!/usr/bin/env bash
# Atajo para docker compose del entorno de rediseño (copia temporal, puerto 8170).
#   ./scripts/diseno.sh up -d
#   ./scripts/diseno.sh down        # detiene (con -v borra la copia)
set -euo pipefail
cd "$(dirname "$0")/.."
export COMPOSE_PROJECT_NAME=odoo-diseno ODOO_HTTP_PORT=8170
exec docker compose -f docker-compose.yml -f docker-compose.diseno.yml "$@"
