#!/usr/bin/env bash
# Remove duplicate property-support workflows from n8n's SQLite DB.
# Keeps only the canonical workflow ID per name (see workflow_ids.json).
set -euo pipefail

REMOTE_DIR="${REMOTE_DIR:-/opt/n8n}"
IDS_FILE="${REMOTE_DIR}/scripts/workflow_ids.json"
DB_PATH="$(docker volume inspect n8n_n8n_data --format '{{.Mountpoint}}')/database.sqlite"

if [[ ! -f "${DB_PATH}" ]]; then
  echo "==> n8n database not found at ${DB_PATH}; skipping cleanup"
  exit 0
fi

if [[ ! -f "${IDS_FILE}" ]]; then
  echo "==> Missing ${IDS_FILE}; deploy scripts first"
  exit 1
fi

python3 - "${DB_PATH}" "${IDS_FILE}" <<'PY'
import json
import sqlite3
import sys

db_path, ids_path = sys.argv[1], sys.argv[2]
canonical = json.load(open(ids_path))
names = tuple(canonical.keys())

conn = sqlite3.connect(db_path)
placeholders = ", ".join("?" * len(names))
rows = conn.execute(
    f"SELECT id, name FROM workflow_entity WHERE name IN ({placeholders})",
    names,
).fetchall()

to_delete = [wid for wid, name in rows if canonical.get(name) != wid]
if not to_delete:
    print("==> No duplicate property-support workflows to remove")
    sys.exit(0)

print(f"==> Removing {len(to_delete)} duplicate workflow(s)")
for wid in to_delete:
    name = next(n for i, n in rows if i == wid)
    print(f"    delete {name} ({wid})")
    conn.execute("DELETE FROM workflow_entity WHERE id = ?", (wid,))
    conn.execute("DELETE FROM shared_workflow WHERE workflowId = ?", (wid,))
    conn.execute("DELETE FROM workflow_history WHERE workflowId = ?", (wid,))
    try:
        conn.execute("DELETE FROM workflow_publish_history WHERE workflowId = ?", (wid,))
    except sqlite3.OperationalError:
        pass
    conn.execute("DELETE FROM execution_entity WHERE workflowId = ?", (wid,))

conn.commit()
print("==> Cleanup complete")
PY
