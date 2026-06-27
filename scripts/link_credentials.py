#!/usr/bin/env python3
"""Patch workflow JSON credential placeholders from scripts/credentials.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CREDENTIALS = json.loads((ROOT / "scripts" / "credentials.json").read_text())
WORKFLOWS = ROOT / "workflows"

PLACEHOLDER_MAP = {
    "GMAIL_CREDENTIAL_ID": "gmailOAuth2",
    "TELEGRAM_CREDENTIAL_ID": "telegramApi",
    "OPENROUTER_CREDENTIAL_ID": "openRouterApi",
}


def patch_workflow(path: Path) -> int:
    wf = json.loads(path.read_text())
    changed = 0
    for node in wf.get("nodes", []):
        creds = node.get("credentials")
        if not creds:
            continue
        for cred_type, cred_ref in list(creds.items()):
            cred_id = cred_ref.get("id", "")
            key = PLACEHOLDER_MAP.get(cred_id)
            if not key or key not in CREDENTIALS:
                continue
            resolved = CREDENTIALS[key]
            if cred_ref.get("id") != resolved["id"] or cred_ref.get("name") != resolved["name"]:
                creds[cred_type] = {"id": resolved["id"], "name": resolved["name"]}
                changed += 1
    if changed:
        path.write_text(json.dumps(wf, indent=2) + "\n")
    return changed


def main() -> None:
    total = 0
    for path in sorted(WORKFLOWS.glob("property-support-*.json")):
        n = patch_workflow(path)
        if n:
            print(f"Linked {n} credential(s) in {path.name}")
            total += n
    if not total:
        print("No credential placeholders to link")


if __name__ == "__main__":
    main()
