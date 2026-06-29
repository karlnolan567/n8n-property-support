#!/usr/bin/env python3
"""Add HTML approval email + webhook Approve/Deny buttons to send workflow."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNIPPETS = ROOT / "scripts" / "snippets"
WF_PATH = ROOT / "workflows" / "property-support-telegram-send.json"


def nid() -> str:
    return str(uuid.uuid4())


def read_snippet(name: str) -> str:
    return (SNIPPETS / name).read_text()


def code_node(name: str, x: int, y: int, snippet: str) -> dict:
    return {
        "parameters": {"jsCode": read_snippet(snippet)},
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [x, y],
    }


def if_node(name: str, x: int, y: int, left: str, right: str, op: str = "equals", typ: str = "string") -> dict:
    return {
        "parameters": {
            "conditions": {
                "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                "conditions": [
                    {
                        "leftValue": left,
                        "rightValue": right,
                        "operator": {"type": typ, "operation": op},
                    }
                ],
                "combinator": "and",
            },
            "options": {},
        },
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.if",
        "typeVersion": 2.2,
        "position": [x, y],
    }


def respond_html(name: str, x: int, y: int, title: str, message: str, color: str) -> dict:
    body = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title></head>
<body style="margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f4f6f8;display:flex;align-items:center;justify-content:center;min-height:100vh;">
  <div style="background:#fff;border-radius:12px;padding:40px 48px;max-width:420px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.08);">
    <div style="width:56px;height:56px;border-radius:50%;background:{color};margin:0 auto 20px;line-height:56px;color:#fff;font-size:28px;">{'&#10003;' if 'Approved' in title else '&#10007;' if 'Denied' in title else '!'}</div>
    <h1 style="margin:0 0 12px;font-size:22px;color:#1f2937;">{title}</h1>
    <p style="margin:0;color:#6b7280;line-height:1.6;">{message}</p>
  </div>
</body></html>"""
    return {
        "parameters": {
            "respondWith": "text",
            "responseBody": body,
            "options": {
                "responseHeaders": {
                    "entries": [{"name": "Content-Type", "value": "text/html; charset=utf-8"}]
                }
            },
        },
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.respondToWebhook",
        "typeVersion": 1.1,
        "position": [x, y],
    }


def patch(wf: dict) -> None:
    names = {n["name"] for n in wf["nodes"]}

    for node in wf["nodes"]:
        if node["name"] == "Store Pending Send":
            node["parameters"]["jsCode"] = read_snippet("store-pending-send.js")
        if node["name"] == "Send Gmail Approval":
            node["parameters"]["emailType"] = "html"
            node["parameters"]["message"] = "={{ $json.approval_body_html }}"
            node.setdefault("parameters", {}).setdefault("options", {})["appendAttribution"] = False
        if node["name"] == "Parse Gmail Approval":
            node["parameters"]["jsCode"] = read_snippet("parse-gmail-send-approval.js")
        if node["name"] == "Load Pending Send":
            node["parameters"]["jsCode"] = read_snippet("load-pending-send.js")

    new_nodes = []
    if "Format Approval Email" not in names:
        new_nodes.append(code_node("Format Approval Email", 40, 120, "format-send-approval-email.js"))
    if "Send Approval Webhook" not in names:
        new_nodes.append({
            "parameters": {
                "path": "send-approval",
                "httpMethod": "GET",
                "responseMode": "responseNode",
                "options": {},
            },
            "id": nid(),
            "name": "Send Approval Webhook",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 2,
            "position": [-800, 760],
            "webhookId": "property-support-send-approval",
        })
    if "Parse Webhook Approval" not in names:
        new_nodes.append(code_node("Parse Webhook Approval", -560, 760, "parse-webhook-send-approval.js"))
    if "Invalid Link?" not in names:
        new_nodes.append(if_node("Invalid Link?", -320, 760, "={{ $json.invalid }}", True, "true", "boolean"))
    if "Pending Found?" not in names:
        new_nodes.append(if_node("Pending Found?", -80, 600, "={{ $json.found }}", True, "true", "boolean"))
    if "Is Webhook?" not in names:
        new_nodes.append(if_node("Is Webhook?", 560, 520, "={{ $('Load Pending Send').item.json.source }}", "webhook"))
    if "Is Webhook Deny?" not in names:
        new_nodes.append(if_node("Is Webhook Deny?", 400, 680, "={{ $('Load Pending Send').item.json.source }}", "webhook"))
    if "Respond Invalid" not in names:
        new_nodes.append(respond_html(
            "Respond Invalid", -80, 880, "Invalid link",
            "This approval link is malformed. Use the buttons in the email or reply APPROVE / DENY.",
            "#d97706",
        ))
    if "Respond Expired" not in names:
        new_nodes.append(respond_html(
            "Respond Expired", 160, 760, "Link expired",
            "This approval was already handled or has expired.",
            "#d97706",
        ))
    if "Webhook Expired?" not in names:
        new_nodes.append(if_node("Webhook Expired?", 80, 760, "={{ $json.source }}", "webhook"))
    if "Respond Approved" not in names:
        new_nodes.append(respond_html(
            "Respond Approved", 800, 440, "Approved",
            "The message has been sent to karlnolan@gmail.com. You can close this tab.",
            "#15803d",
        ))
    if "Respond Denied" not in names:
        new_nodes.append(respond_html(
            "Respond Denied", 640, 680, "Denied",
            "The message was not sent. You can close this tab.",
            "#b91c1c",
        ))

    wf["nodes"].extend(new_nodes)

    wf["connections"]["Store Pending Send"] = {
        "main": [[{"node": "Format Approval Email", "type": "main", "index": 0}]]
    }
    wf["connections"]["Format Approval Email"] = {
        "main": [[{"node": "Send Gmail Approval", "type": "main", "index": 0}]]
    }

    wf["connections"]["Send Approval Webhook"] = {
        "main": [[{"node": "Parse Webhook Approval", "type": "main", "index": 0}]]
    }
    wf["connections"]["Parse Webhook Approval"] = {
        "main": [[{"node": "Invalid Link?", "type": "main", "index": 0}]]
    }
    wf["connections"]["Invalid Link?"] = {
        "main": [
            [{"node": "Respond Invalid", "type": "main", "index": 0}],
            [{"node": "Load Pending Send", "type": "main", "index": 0}],
        ]
    }

    wf["connections"]["Parse Gmail Approval"] = {
        "main": [[{"node": "Load Pending Send", "type": "main", "index": 0}]]
    }
    wf["connections"]["Load Pending Send"] = {
        "main": [[{"node": "Pending Found?", "type": "main", "index": 0}]]
    }
    wf["connections"]["Pending Found?"] = {
        "main": [
            [{"node": "Approved?", "type": "main", "index": 0}],
            [{"node": "Webhook Expired?", "type": "main", "index": 0}],
        ]
    }
    wf["connections"]["Webhook Expired?"] = {
        "main": [
            [{"node": "Respond Expired", "type": "main", "index": 0}],
            [],
        ]
    }

    wf["connections"]["Notify Send Approved"] = {
        "main": [[{"node": "Is Webhook?", "type": "main", "index": 0}]]
    }
    wf["connections"]["Is Webhook?"] = {
        "main": [
            [{"node": "Respond Approved", "type": "main", "index": 0}],
            [],
        ]
    }
    wf["connections"]["Notify Send Denied"] = {
        "main": [[{"node": "Is Webhook Deny?", "type": "main", "index": 0}]]
    }
    wf["connections"]["Is Webhook Deny?"] = {
        "main": [
            [{"node": "Respond Denied", "type": "main", "index": 0}],
            [],
        ]
    }
    wf["connections"]["Respond Approved"] = {"main": [[]]}
    wf["connections"]["Respond Denied"] = {"main": [[]]}
    wf["connections"]["Respond Expired"] = {"main": [[]]}
    wf["connections"]["Respond Invalid"] = {"main": [[]]}


def main() -> None:
    wf = json.loads(WF_PATH.read_text())
    patch(wf)
    WF_PATH.write_text(json.dumps(wf, indent=2) + "\n")

    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "apply_snippets", ROOT / "scripts" / "apply_snippets.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.patch_workflow(WF_PATH)
    print(f"Patched {WF_PATH.name}")


if __name__ == "__main__":
    main()
