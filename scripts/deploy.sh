#!/usr/bin/env bash
set -euo pipefail

VPS_HOST="${VPS_HOST:-root@178.104.254.165}"
REMOTE_DIR="/opt/n8n"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "==> Syncing n8n stack to ${VPS_HOST}:${REMOTE_DIR}"
ssh "${VPS_HOST}" "mkdir -p ${REMOTE_DIR}/local-files/escalations ${REMOTE_DIR}/local-files/sends ${REMOTE_DIR}/workflows ${REMOTE_DIR}/scripts && chown -R 1000:1000 ${REMOTE_DIR}/local-files 2>/dev/null || true"

rsync -avz --exclude '.env' \
  "${ROOT_DIR}/docker-compose.yml" \
  "${ROOT_DIR}/.env.example" \
  "${ROOT_DIR}/README.md" \
  "${ROOT_DIR}/DEMO.md" \
  "${ROOT_DIR}/CREDENTIALS.md" \
  "${VPS_HOST}:${REMOTE_DIR}/"

rsync -avz "${ROOT_DIR}/workflows/" "${VPS_HOST}:${REMOTE_DIR}/workflows/"
rsync -avz "${ROOT_DIR}/scripts/" "${VPS_HOST}:${REMOTE_DIR}/scripts/"

if ! ssh "${VPS_HOST}" "test -f ${REMOTE_DIR}/.env"; then
  echo "==> Creating ${REMOTE_DIR}/.env from example (edit before production use)"
  ssh "${VPS_HOST}" "cp ${REMOTE_DIR}/.env.example ${REMOTE_DIR}/.env"
fi

echo "==> Starting stack"
ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && docker compose pull && docker compose up -d"

echo ""
echo "==> Waiting for Cloudflare quick tunnel..."
sleep 8
TUNNEL_HOST=$(ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && docker compose logs cloudflared 2>&1 | grep -o '[a-z0-9-]*\\.trycloudflare\\.com' | head -1" || true)
if [[ -n "${TUNNEL_HOST}" ]]; then
  echo "==> Setting N8N_PUBLIC_HOST=${TUNNEL_HOST}"
  ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && sed -i 's/^N8N_PUBLIC_HOST=.*/N8N_PUBLIC_HOST=${TUNNEL_HOST}/' .env && docker compose up -d n8n"
fi

echo ""
echo "==> Cloudflare quick tunnel URL:"
echo "https://${TUNNEL_HOST:-<check cloudflared logs>}"
