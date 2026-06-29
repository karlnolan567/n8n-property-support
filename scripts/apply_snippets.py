#!/usr/bin/env python3
"""Patch Code node bodies in workflow JSON from scripts/snippets/*.js."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNIPPETS = ROOT / "scripts" / "snippets"
WORKFLOWS = ROOT / "workflows"

# Code node name -> snippet file
NODE_SNIPPETS = {
    "Validate Input": "validate-input.js",
    "Parse Classify": "parse-classify.js",
    "Prepare Compose": "prepare-compose.js",
    "Parse Reply": "parse-reply.js",
    "Parse Manager Brief": "parse-manager-brief.js",
    "Sanitize Telegram Reply": "sanitize-telegram-reply.js",
    "Format Escalation": "format-escalation.js",
    "Store Pending Escalation": "store-pending-escalation.js",
    "Parse Telegram Callback": "parse-telegram-callback.js",
    "Load Pending Escalation": "load-pending-escalation.js",
    "Parse Send Command": "parse-send-command.js",
    "Store Pending Send": "store-pending-send.js",
    "Parse Gmail Approval": "parse-gmail-send-approval.js",
    "Load Pending Send": "load-pending-send.js",
}


def patch_workflow(path: Path) -> int:
    wf = json.loads(path.read_text())
    changed = 0
    for node in wf.get("nodes", []):
        snippet_name = NODE_SNIPPETS.get(node.get("name", ""))
        if not snippet_name:
            continue
        snippet = (SNIPPETS / snippet_name).read_text()
        if node.get("parameters", {}).get("jsCode") != snippet:
            node.setdefault("parameters", {})["jsCode"] = snippet
            changed += 1
    if changed:
        path.write_text(json.dumps(wf, indent=2) + "\n")
    return changed


def main() -> None:
    total = 0
    for path in sorted(WORKFLOWS.glob("property-support-*.json")):
        n = patch_workflow(path)
        if n:
            print(f"Patched {n} node(s) in {path.name}")
            total += n
    if not total:
        print("No snippet changes to apply")


if __name__ == "__main__":
    main()
