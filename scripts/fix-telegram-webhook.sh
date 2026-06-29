#!/usr/bin/env bash
# Activate property-support-telegram and point Telegram at the n8n Webhook node URL.
set -euo pipefail

REMOTE_DIR="${REMOTE_DIR:-/opt/n8n}"
TELEGRAM_WF_ID="3bcb7231-98a2-4e80-b1bd-333e7b355eda"
SEND_WF_ID="a1b2c3d4-e5f6-7890-abcd-ef1234567891"
CORE_WF_ID="c22d57b4-ad44-4e56-af0f-c644e2860a28"
DB="/var/lib/docker/volumes/n8n_n8n_data/_data/database.sqlite"

cd "${REMOTE_DIR}"

HOST=$(grep '^N8N_PUBLIC_HOST=' .env | cut -d= -f2)
WEBHOOK_URL="https://${HOST}/webhook/telegram-inbound"

echo "==> Import workflows"
python3 scripts/sync_subworkflow_inputs.py
python3 scripts/apply_snippets.py
python3 scripts/patch-send-approval-email.py
python3 scripts/patch-gmail-no-attribution.py
python3 scripts/link_credentials.py
docker compose exec -T n8n n8n import:workflow --input="/import/property-support-telegram.json"
docker compose exec -T n8n n8n import:workflow --input="/import/property-support-telegram-send.json"
docker compose exec -T n8n n8n import:workflow --input="/import/property-support-gmail.json"
docker compose exec -T n8n n8n import:workflow --input="/import/property-support-core.json"

echo "==> Publish core + telegram + send (n8n 2.x requires publish for sub-workflows and webhooks)"
docker compose exec -T n8n n8n publish:workflow --id="${CORE_WF_ID}"
docker compose exec -T n8n n8n publish:workflow --id="${TELEGRAM_WF_ID}"
docker compose exec -T n8n n8n publish:workflow --id="${SEND_WF_ID}"

echo "==> Activate telegram + send; clear stale webhook registrations"
docker compose stop n8n
python3 - <<PY
import sqlite3
from datetime import datetime, timezone

conn = sqlite3.connect("${DB}")
cur = conn.cursor()
cur.execute("PRAGMA wal_checkpoint(TRUNCATE)")
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

cur.execute("DELETE FROM webhook_entity")
cur.execute("UPDATE workflow_entity SET active=0")

for wid in ("${CORE_WF_ID}", "${TELEGRAM_WF_ID}", "${SEND_WF_ID}"):
    vid = cur.execute("SELECT versionId FROM workflow_entity WHERE id=?", (wid,)).fetchone()[0]
    cur.execute("DELETE FROM workflow_published_version WHERE workflowId=?", (wid,))
    cur.execute(
        "INSERT INTO workflow_published_version (workflowId, publishedVersionId, createdAt, updatedAt) VALUES (?,?,?,?)",
        (wid, vid, now, now),
    )
    cur.execute("UPDATE workflow_entity SET activeVersionId=? WHERE id=?", (vid, wid))

cur.execute("UPDATE workflow_entity SET active=1 WHERE id IN ('${TELEGRAM_WF_ID}', '${SEND_WF_ID}')")
conn.commit()
print("telegram + send active, core published-but-inactive")
PY

docker compose up -d n8n
sleep 25

echo "==> Test n8n webhook"
HTTP=$(curl -s -o /tmp/webhook-test.out -w "%{http_code}" -X POST "${WEBHOOK_URL}" \
  -H "Content-Type: application/json" \
  -d '{"update_id":1,"message":{"message_id":1,"from":{"id":111,"first_name":"Test","username":"testuser"},"chat":{"id":111,"type":"private"},"date":1,"text":"webhook ping"}}')
echo "POST ${WEBHOOK_URL} -> HTTP ${HTTP}"
head -c 120 /tmp/webhook-test.out; echo
test "${HTTP}" = "200"

echo "==> Register Telegram setWebhook"
TOKEN=$(docker compose exec -T n8n n8n export:credentials --all --decrypted 2>/dev/null \
  | python3 -c "import sys,json; raw=sys.stdin.read(); s=raw[raw.find('['):]; data=json.loads(s); print(next(c['data']['accessToken'] for c in data if c.get('type')=='telegramApi'))")
curl -s "https://api.telegram.org/bot${TOKEN}/deleteWebhook?drop_pending_updates=true" | python3 -m json.tool
curl -s -G "https://api.telegram.org/bot${TOKEN}/setWebhook" \
  --data-urlencode "url=${WEBHOOK_URL}" \
  --data-urlencode "allowed_updates=[\"message\",\"callback_query\"]" \
  --data-urlencode "drop_pending_updates=true" | python3 -m json.tool

echo ""
curl -s "https://api.telegram.org/bot${TOKEN}/getWebhookInfo" | python3 -m json.tool
echo ""
echo "Done. Message @n8n_karl_local_bot in Telegram."
