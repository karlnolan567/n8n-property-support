#!/usr/bin/env bash
# Automated checks runnable without user API keys.
set -euo pipefail

VPS_HOST="${VPS_HOST:-root@178.104.254.165}"
REMOTE_DIR="/opt/n8n"
PASS="${N8N_BASIC_AUTH_PASSWORD:-change-me-to-a-strong-password}"

echo "==> 1. n8n container health"
ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && docker compose ps"

echo ""
echo "==> 2. Cloudflare tunnel URL"
TUNNEL=$(ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && docker compose logs cloudflared 2>&1 | grep -o 'https://[^ ]*trycloudflare.com' | head -1")
echo "Tunnel: ${TUNNEL}"
test -n "${TUNNEL}"

echo ""
echo "==> 3. n8n HTTP health"
CODE=$(curl -s -o /dev/null -w "%{http_code}" -u "admin:${PASS}" "${TUNNEL}/healthz")
echo "healthz status: ${CODE}"
test "${CODE}" = "200"

echo ""
echo "==> 4. Workflows imported"
ssh "${VPS_HOST}" "cd ${REMOTE_DIR} && docker compose exec -T n8n n8n list:workflow" | tee /tmp/n8n-workflows.txt
grep -q property-support-core /tmp/n8n-workflows.txt
grep -q property-support-gmail /tmp/n8n-workflows.txt
grep -q property-support-telegram /tmp/n8n-workflows.txt

echo ""
echo "==> 5. Daft.ie scrape reachability (listing page HTTP 200)"
DAFT_CODE=$(curl -s -o /dev/null -w "%{http_code}" -A "PropertySupportDemo/1.0" "https://www.daft.ie/property-for-sale/ireland")
echo "daft.ie status: ${DAFT_CODE}"
test "${DAFT_CODE}" = "200"

echo ""
echo "==> Automated checks passed."
echo ""
echo "Manual e2e (requires credentials in n8n UI — see CREDENTIALS.md):"
echo "  - Email karlnolancompany@gmail.com with a Daft URL → draft in Gmail"
echo "  - Telegram bot: angry message + property question → instant reply + manager email"
echo "  - Verify manager email at karlnolan@gmail.com includes summary + 3 solutions"
