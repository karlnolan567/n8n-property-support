#!/usr/bin/env python3
"""Convert n8n CLI export (array) into a single importable workflow JSON file."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORTS = ROOT / "workflows" / ".exports"
OUT = ROOT / "workflows"

# n8n export filename -> canonical workflow filename
MAP = {
    "core-export.json": "property-support-core.json",
    "gmail-export.json": "property-support-gmail.json",
    "telegram-export.json": "property-support-telegram.json",
}

STRIP_KEYS = {
    "updatedAt",
    "createdAt",
    "description",
    "isArchived",
    "staticData",
    "nodeGroups",
    "pinData",
    "versionCounter",
    "triggerCount",
    "sourceWorkflowId",
    "activeVersionId",
    "shared",
    "versionMetadata",
}


def normalize(workflow: dict) -> dict:
    out = {k: v for k, v in workflow.items() if k not in STRIP_KEYS}
    if isinstance(out.get("tags"), list):
        out["tags"] = [{"name": t["name"]} if isinstance(t, dict) else {"name": t} for t in out["tags"]]
    # Drop stale placeholder credential entries; keep real openRouterApi links.
    for node in out.get("nodes", []):
        creds = node.get("credentials")
        if not creds:
            continue
        creds.pop("httpHeaderAuth", None)
    return out


def main() -> None:
    for src_name, dest_name in MAP.items():
        src = EXPORTS / src_name
        if not src.exists():
            print(f"skip {src_name} (not found)", file=sys.stderr)
            continue
        data = json.loads(src.read_text())
        workflow = data[0] if isinstance(data, list) else data
        dest = OUT / dest_name
        dest.write_text(json.dumps(normalize(workflow), indent=2) + "\n")
        print(f"Wrote {dest}")


if __name__ == "__main__":
    main()
