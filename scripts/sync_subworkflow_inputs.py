#!/usr/bin/env python3
"""Apply sub-workflow input schema to core trigger and parent Run Core nodes."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "scripts" / "subworkflow_inputs.json").read_text())
TEST_INPUT = json.loads((ROOT / "scripts" / "test_input.json").read_text())
WORKFLOW_IDS = json.loads((ROOT / "scripts" / "workflow_ids.json").read_text())


def patch_core(path: Path) -> None:
    wf = json.loads(path.read_text())
    for node in wf["nodes"]:
        if node.get("name") == "When Called":
            node["parameters"] = dict(CFG["trigger"])
            node["typeVersion"] = 1.2
            node.pop("disabled", None)
    wf.pop("pinData", None)
    wf["pinData"] = {"When Called": [{"json": TEST_INPUT}]}
    path.write_text(json.dumps(wf, indent=2) + "\n")


def patch_parent(path: Path) -> None:
    wf = json.loads(path.read_text())
    for node in wf["nodes"]:
        if node.get("name") != "Run Core":
            continue
        node["parameters"] = {
            "source": CFG["runCore"]["source"],
            "workflowId": {
                "__rl": True,
                "mode": "id",
                "value": WORKFLOW_IDS["property-support-core"],
                "cachedResultName": "property-support-core",
            },
            "mode": CFG["runCore"]["mode"],
            "workflowInputs": CFG["runCore"]["workflowInputs"],
            "options": CFG["runCore"]["options"],
        }
        node["typeVersion"] = 1.3
    path.write_text(json.dumps(wf, indent=2) + "\n")


def main() -> None:
    patch_core(ROOT / "workflows" / "property-support-core.json")
    for name in ("property-support-gmail.json", "property-support-telegram.json"):
        patch_parent(ROOT / "workflows" / name)
    print("Synced sub-workflow input schema")


if __name__ == "__main__":
    main()
