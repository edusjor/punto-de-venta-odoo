#!/usr/bin/env bash
# Instala el PdV desde cero para un restaurante NUEVO en un servidor Ubuntu:
# Docker, .env con claves aleatorias, base vacía (odoo_pos) con todos los
# módulos del PdV y los de addons/custom, HTTPS con Caddy y respaldo diario.
# La base queda sin productos, mesas ni empleados (solo el administrador).
#
#   sudo ./scripts/instalar.sh --dominio pos.ejemplo.com --correo soporte@ejemplo.com \
#        --restaurante "Nombre del restaurante" [--ciudad "San José"] \
#        [--admin soporte@ejemplo.com] [--logo logo.png]
#
#   ./scripts/instalar.sh --local --restaurante "Prueba"   # en una PC: sin HTTPS ni cron
#   (para no chocar con otro Odoo local: COMPOSE_PROJECT_NAME=odoo-prueba ODOO_HTTP_PORT=8169)
#
# Para mover un restaurante que ya existe (con sus datos) use DEPLOY.md y restore.sh.
# Se puede volver a ejecutar: reutiliza el .env y no toca una base que ya exista.
# El blindaje del servidor (ufw, fail2ban, SSH) va aparte: skill configurar-vps.
set -euo pipefail
cd "$(dirname "$0")/.."

DOMINIO=""; CORREO=""; RESTAURANTE=""; CIUDAD="San José"; ADMIN=""; LOGO=""; LOCAL=0
while [ $# -gt 0 ]; do case "$1" in
    --dominio) DOMINIO="$2"; shift 2;;
    --correo) CORREO="$2"; shift 2;;
    --restaurante) RESTAURANTE="$2"; shift 2;;
    --ciudad) CIUDAD="$2"; shift 2;;
    --admin) ADMIN="$2"; shift 2;;
    --logo) LOGO="$2"; shift 2;;
    --local) LOCAL=1; shift;;
    *) echo "Opción desconocida: $1"; sed -n '2,17p' "$0"; exit 2;;
esac; done

paso(){ echo; echo "=== $* ==="; }
falla(){ echo "ERROR: $*" >&2; exit 1; }
gen(){ openssl rand -base64 48 | tr -d '/+=\n' | cut -c1-32; }

[ -n "$RESTAURANTE" ] || falla "Falta --restaurante"
if [ "$LOCAL" = 0 ]; then
    [ "$(id -u)" = 0 ] || falla "Ejecutar con sudo"
    [ -n "$DOMINIO" ] && [ -n "$CORREO" ] || falla "Faltan --dominio y --correo (o usar --local)"
fi
[ -z "$LOGO" ] || [ -f "$LOGO" ] || falla "No existe el logo $LOGO"
DB=odoo_pos   # fijo: dbfilter = ^odoo_pos$ en config/odoo.prod.conf

if [ "$LOCAL" = 1 ]; then
    COMPOSE=(docker compose)
else
    COMPOSE=(./scripts/prod.sh)
fi
dc(){ "${COMPOSE[@]}" "$@"; }

paso "1. Archivos"
# Copiados desde Windows pueden traer CRLF: en Linux rompen bash, odoo.conf y el .env
find scripts config addons docker-compose*.yml -type f \
    \( -name '*.sh' -o -name '*.py' -o -name '*.conf' -o -name '*.yml' -o -name '*.xml' \
       -o -name '*.js' -o -name '*.csv' -o -name Caddyfile \) -exec sed -i 's/\r$//' {} +
chmod +x scripts/*.sh
echo "Finales de línea en LF"

paso "2. Docker"
if ! command -v docker >/dev/null; then
    [ "$LOCAL" = 0 ] || falla "Docker no está instalado"
    curl -fsSL https://get.docker.com | sh
fi
docker --version && docker compose version

paso "3. Configuración (.env)"
if [ -f .env ]; then
    sed -i 's/\r$//' .env
    echo ".env existente: se reutiliza (sus claves no cambian)"
else
    imagen(){ grep -E "^$1=" .env.example | cut -d= -f2; }
    ADMIN="${ADMIN:-${CORREO:-admin}}"
    umask 077
    cat > .env <<EOF
# Generado por scripts/instalar.sh el $(date '+%F %T'). NO subir a Git.
ODOO_IMAGE=$(imagen ODOO_IMAGE)
POSTGRES_IMAGE=$(imagen POSTGRES_IMAGE)

POSTGRES_USER=odoo
POSTGRES_PASSWORD=$(gen)
ODOO_MASTER_PASSWORD=$(gen)
ODOO_HTTP_PORT=${ODOO_HTTP_PORT:-8069}

ODOO_DOMAIN=$DOMINIO
ACME_EMAIL=$CORREO

ODOO_DB=$DB
ODOO_COMPANY_NAME=$RESTAURANTE
ODOO_COMPANY_CITY=$CIUDAD
ODOO_ADMIN_LOGIN=$ADMIN
ODOO_ADMIN_PASSWORD=$(gen)
ODOO_ADMIN_PIN=$(shuf -i 100000-999999 -n 1)
EOF
    umask 022
    echo ".env creado con claves aleatorias (permisos 600)"
fi
envval(){ grep -E "^$1=" .env | cut -d= -f2-; }
DOMINIO="$(envval ODOO_DOMAIN)"; ADMIN="$(envval ODOO_ADMIN_LOGIN)"

if [ "$LOCAL" = 0 ]; then
    ip_dns="$(getent ahostsv4 "$DOMINIO" | awk 'NR==1{print $1}')"
    ip_vps="$(curl -4 -fsS --max-time 5 https://ifconfig.me || true)"
    if [ "$ip_dns" = "$ip_vps" ]; then echo "DNS: $DOMINIO -> $ip_dns"
    else echo "AVISO: $DOMINIO apunta a '${ip_dns:-nada}' y este servidor es '$ip_vps'. Sin eso no habrá HTTPS."; fi
fi

paso "4. Base de datos y Odoo"
dc config --quiet
dc pull -q
dc up -d db odoo
for i in $(seq 1 40); do
    dc ps --format '{{.Service}} {{.Health}}' | grep '^odoo healthy' >/dev/null && break
    [ "$i" = 40 ] && falla "Odoo no arrancó: ${COMPOSE[*]} logs odoo"
    sleep 5
done
echo "db y odoo en marcha"

paso "5. Base $DB"
if dc exec -T db sh -c 'psql -U "$POSTGRES_USER" -d postgres -tAl' | cut -d'|' -f1 | grep -x "$DB" >/dev/null; then
    echo "La base $DB ya existe: no se modifica"
else
    echo "Creando $DB (1-3 minutos) ..."
    dc exec -T -e "NEW_ADMIN_LOGIN=$ADMIN" -e "NEW_ADMIN_PASSWORD=$(envval ODOO_ADMIN_PASSWORD)" odoo \
        sh -c "odoo db init '$DB' --language es_419 --country cr --username \"\$NEW_ADMIN_LOGIN\" --password \"\$NEW_ADMIN_PASSWORD\" > /tmp/dbinit.log 2>&1" \
        || falla "odoo db init falló (ver /tmp/dbinit.log en el contenedor odoo)"

    MODULOS="point_of_sale,pos_restaurant,pos_hr"
    for m in addons/custom/*/__manifest__.py; do [ -f "$m" ] && MODULOS="$MODULOS,$(basename "$(dirname "$m")")"; done
    echo "Instalando módulos: $MODULOS"
    dc exec -T odoo odoo -d "$DB" -i "$MODULOS" --stop-after-init --no-http --log-level=warn

    echo "Compañía, moneda, zona horaria e inicio en el PdV ..."
    dc cp scripts/configure-db.py odoo:/tmp/configure-db.py >/dev/null
    dc exec -T -e "COMPANY_NAME=$(envval ODOO_COMPANY_NAME)" -e "COMPANY_CITY=$(envval ODOO_COMPANY_CITY)" odoo \
        sh -c "odoo shell -d '$DB' --no-http --log-level=warn < /tmp/configure-db.py"

    echo "Administrador, PIN, logo y URL pública ..."
    dc exec -T -u root odoo rm -f /tmp/company_logo.b64
    if [ -n "$LOGO" ]; then
        base64 -w0 "$LOGO" > /tmp/company_logo.b64
        dc cp /tmp/company_logo.b64 odoo:/tmp/company_logo.b64 >/dev/null
        rm -f /tmp/company_logo.b64
    fi
    URL="https://$DOMINIO"; [ "$LOCAL" = 1 ] && URL="http://localhost:$(envval ODOO_HTTP_PORT)"
    dc cp scripts/setup-admin-produccion.py odoo:/tmp/setup-admin-produccion.py >/dev/null
    dc exec -T -e "ADMIN_PIN=$(envval ODOO_ADMIN_PIN)" -e "BASE_URL=$URL" odoo \
        sh -c "odoo shell -d '$DB' --no-http --log-level=warn < /tmp/setup-admin-produccion.py"

    dc restart odoo >/dev/null
fi

if [ "$LOCAL" = 0 ]; then
    paso "6. HTTPS (Caddy)"
    dc up -d
    for i in $(seq 1 40); do
        dc logs caddy 2>&1 | grep "certificate obtained successfully" >/dev/null && { echo "Certificado obtenido"; break; }
        curl -fsS --max-time 5 "https://$DOMINIO/web/health" >/dev/null 2>&1 && { echo "HTTPS ya activo"; break; }
        [ "$i" = 40 ] && echo "AVISO: sin certificado todavía. Revisar: ./scripts/prod.sh logs caddy"
        sleep 3
    done

    paso "7. Respaldo diario (03:00, 14 días)"
    DIR="$(pwd)"
    (crontab -l 2>/dev/null | grep -vF "cd $DIR && ./scripts/backup.sh"; \
     echo "0 3 * * * cd $DIR && ./scripts/backup.sh >> backups/backup.log 2>&1") | crontab -
    mkdir -p backups && chmod 700 backups
    crontab -l | grep -F "$DIR"
fi

paso "Listo"
if [ "$LOCAL" = 1 ]; then echo "URL:      http://localhost:$(envval ODOO_HTTP_PORT)"; else echo "URL:      https://$DOMINIO"; fi
echo "Usuario:  $ADMIN"
echo "Clave y PIN del administrador: grep -E '^ODOO_ADMIN_(PASSWORD|PIN)=' $(pwd)/.env"
echo "Siguiente: entrar como administrador y crear la caja, productos, mesas y empleados"
echo "(docs/GUIA-USUARIOS.md). Copiar backups/ fuera del servidor con regularidad."
