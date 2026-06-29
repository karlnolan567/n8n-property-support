#!/usr/bin/env bash
set -euo pipefail

REMOTE_DIR="${REMOTE_DIR:-/opt/n8n}"

cd "${REMOTE_DIR}"

echo "==> Syncing sub-workflow input schema"
python3 scripts/sync_subworkflow_inputs.py
python3 scripts/apply_snippets.py
python3 scripts/link_credentials.py

echo "==> Removing duplicate property-support workflows"
bash scripts/cleanup-duplicate-workflows.sh

echo "==> Importing workflows into n8n container (updates in place by ID)"
for f in workflows/property-support-core.json workflows/property-support-gmail.json workflows/property-support-telegram.json workflows/property-support-telegram-send.json workflows/property-support-whatsapp.json; do
  echo "Importing ${f}"
  docker compose exec -T n8n n8n import:workflow --input="/import/$(basename "${f}")"
done

CORE_ID=$(python3 -c 'import json; print(json.load(open("scripts/workflow_ids.json"))["property-support-core"])')
SEND_ID=$(python3 -c 'import json; print(json.load(open("scripts/workflow_ids.json"))["property-support-telegram-send"])')
echo ""
echo "==> Publishing sub-workflows (required for Execute Workflow in n8n 2.x)"
docker compose exec -T n8n n8n publish:workflow --id="${CORE_ID}"
docker compose exec -T n8n n8n publish:workflow --id="${SEND_ID}"
docker compose restart n8n
sleep 8

echo ""
echo "==> Imported. You should have exactly one of each workflow:"
docker compose exec -T n8n n8n list:workflow | grep property-support || true
echo ""
echo "In n8n UI:"
echo "  1. Open each workflow and link credentials if nodes show warnings (see CREDENTIALS.md)"
echo "  2. Activate property-support-gmail, property-support-telegram, property-support-telegram-send, and property-support-whatsapp"
echo "  3. For Telegram: bash scripts/fix-telegram-webhook.sh (imports, publishes, activates telegram + send)"
