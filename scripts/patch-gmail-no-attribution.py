#!/usr/bin/env python3
"""Set appendAttribution=false on all Gmail send nodes."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / "workflows"


def patch_gmail_nodes(wf: dict) -> int:
    changed = 0
    for node in wf.get("nodes", []):
        if node.get("type") != "n8n-nodes-base.gmail":
            continue
        params = node.get("parameters", {})
        if params.get("resource") != "message" or params.get("operation") != "send":
            continue
        opts = params.setdefault("options", {})
        if opts.get("appendAttribution") is not False:
            opts["appendAttribution"] = False
            changed += 1
    return changed


def main() -> None:
    total = 0
    for path in sorted(WORKFLOWS.glob("property-support-*.json")):
        wf = json.loads(path.read_text())
        n = patch_gmail_nodes(wf)
        if n:
            path.write_text(json.dumps(wf, indent=2) + "\n")
            print(f"Patched {n} Gmail node(s) in {path.name}")
            total += n
    if not total:
        print("All Gmail send nodes already have appendAttribution=false")


if __name__ == "__main__":
    main()
