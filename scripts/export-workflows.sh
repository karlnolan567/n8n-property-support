#!/usr/bin/env bash
# Pull live workflows from n8n (with credential links) into workflows/.exports/
set -euo pipefail

VPS_HOST="${VPS_HOST:-root@178.104.254.165}"
REMOTE_DIR="${REMOTE_DIR:-/opt/n8n}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EXPORT_DIR="${ROOT_DIR}/workflows/.exports"
IDS_FILE="${ROOT_DIR}/scripts/workflow_ids.json"

mkdir -p "${EXPORT_DIR}"

core_id=$(python3 -c "import json; print(json.load(open('${IDS_FILE}'))['property-support-core'])")
gmail_id=$(python3 -c "import json; print(json.load(open('${IDS_FILE}'))['property-support-gmail'])")
telegram_id=$(python3 -c "import json; print(json.load(open('${IDS_FILE}'))['property-support-telegram'])")

ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && \
  docker compose exec -T n8n n8n export:workflow --id=${core_id} --output=/home/node/.n8n/core-export.json && \
  docker compose exec -T n8n n8n export:workflow --id=${gmail_id} --output=/home/node/.n8n/gmail-export.json && \
  docker compose exec -T n8n n8n export:workflow --id=${telegram_id} --output=/home/node/.n8n/telegram-export.json && \
  docker compose cp n8n:/home/node/.n8n/core-export.json /tmp/core-export.json && \
  docker compose cp n8n:/home/node/.n8n/gmail-export.json /tmp/gmail-export.json && \
  docker compose cp n8n:/home/node/.n8n/telegram-export.json /tmp/telegram-export.json"

scp "${VPS_HOST}:/tmp/core-export.json" "${EXPORT_DIR}/core-export.json"
scp "${VPS_HOST}:/tmp/gmail-export.json" "${EXPORT_DIR}/gmail-export.json"
scp "${VPS_HOST}:/tmp/telegram-export.json" "${EXPORT_DIR}/telegram-export.json"

python3 "${ROOT_DIR}/scripts/normalize_workflow_export.py"
python3 "${ROOT_DIR}/scripts/apply_snippets.py"

echo "==> Exported and normalized workflows in ${ROOT_DIR}/workflows/"
