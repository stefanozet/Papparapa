#!/usr/bin/env bash
# Aggiorna Papparapa in produzione: git pull, dipendenze, backup del DB,
# restart del servizio e health check. Va eseguito sul server, come utente
# applicativo (`bor`). Vedi DEPLOY-PRODUZIONE.md.
set -euo pipefail

PROJECT_DIR="${PAPPARAPA_DIR:-$(cd "$(dirname "$0")" && pwd)}"
SERVICE="${PAPPARAPA_SERVICE:-papparapa}"
# L'app ascolta sul gateway docker0, non su loopback: il reverse proxy Caddy
# gira in un container e non raggiungerebbe 127.0.0.1. Vedi DEPLOY-PRODUZIONE.md.
HEALTH_URL="${PAPPARAPA_HEALTH_URL:-http://172.17.0.1:8000/api/health}"
BACKUP_DIR="${PAPPARAPA_BACKUP_DIR:-$HOME/papparapa-backups}"

cd "$PROJECT_DIR"

echo "▶ git pull"
git pull --ff-only

echo "▶ dipendenze"
backend/.venv/bin/pip install -q -r backend/requirements.txt

# Il DB è un file SQLite non versionato: una copia prima del restart rende
# reversibile un deploy che cambia lo schema.
if [ -f backend/papparapa.db ]; then
  mkdir -p "$BACKUP_DIR"
  cp backend/papparapa.db "$BACKUP_DIR/papparapa-$(date +%Y%m%d-%H%M%S).db"
  echo "▶ backup DB in $BACKUP_DIR"
fi

echo "▶ restart $SERVICE"
sudo systemctl restart "$SERVICE"

echo "▶ health check"
for _ in $(seq 1 15); do
  if curl -fsS "$HEALTH_URL" > /dev/null 2>&1; then
    echo "  ✔ $(curl -fsS "$HEALTH_URL")"
    exit 0
  fi
  sleep 1
done

echo "  ✗ l'app non risponde su $HEALTH_URL" >&2
echo "    journalctl -u $SERVICE -n 50 --no-pager" >&2
exit 1
