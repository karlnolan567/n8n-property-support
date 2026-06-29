#!/usr/bin/env python3
"""Add Telegram approve/deny gate before manager escalation emails."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNIPPETS = ROOT / "scripts" / "snippets"


def nid() -> str:
    return str(uuid.uuid4())


def read_snippet(name: str) -> str:
    return (SNIPPETS / name).read_text()


def code_node(name: str, x: int, y: int, snippet: str, node_id: str | None = None) -> dict:
    return {
        "parameters": {"jsCode": read_snippet(snippet)},
        "id": node_id or nid(),
        "name": name,
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [x, y],
    }


def telegram_cred() -> dict:
    return {"telegramApi": {"id": "g6qsXXGggwPM7iHm", "name": "Telegram account"}}


def gmail_cred() -> dict:
    return {"gmailOAuth2": {"id": "emRLoLSv4Dfeqn4J", "name": "Gmail account"}}


def send_approval_node(x: int, y: int) -> dict:
    return {
        "parameters": {
            "chatId": "={{ $json.manager_chat_id }}",
            "text": "={{ $json.approval_text }}",
            "replyMarkup": "inlineKeyboard",
            "inlineKeyboard": {
                "rows": [
                    {
                        "row": {
                            "buttons": [
                                {
                                    "text": "Approve",
                                    "additionalFields": {
                                        "callback_data": "={{ $json.approve_callback }}",
                                    },
                                },
                                {
                                    "text": "Deny",
                                    "additionalFields": {
                                        "callback_data": "={{ $json.deny_callback }}",
                                    },
                                },
                            ],
                        },
                    },
                ],
            },
            "additionalFields": {"appendAttribution": False},
        },
        "id": nid(),
        "name": "Send Approval Request",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1.2,
        "position": [x, y],
        "credentials": telegram_cred(),
        "onError": "continueRegularOutput",
    }


def answer_callback_node(name: str, x: int, y: int, text_expr: str) -> dict:
    return {
        "parameters": {
            "resource": "callback",
            "operation": "answerQuery",
            "queryId": "={{ $json.callback_query_id }}",
            "additionalFields": {"text": text_expr},
        },
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1.2,
        "position": [x, y],
        "credentials": telegram_cred(),
        "onError": "continueRegularOutput",
    }


def delete_approval_message_node(x: int, y: int) -> dict:
    return {
        "parameters": {
            "resource": "message",
            "operation": "deleteMessage",
            "chatId": "={{ $('Load Pending Escalation').item.json.manager_chat_id }}",
            "messageId": "={{ $('Load Pending Escalation').item.json.approval_message_id }}",
        },
        "id": nid(),
        "name": "Delete Approval Message",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1.2,
        "position": [x, y],
        "credentials": telegram_cred(),
        "onError": "continueRegularOutput",
    }


def email_manager_node(x: int, y: int) -> dict:
    return {
        "parameters": {
            "resource": "message",
            "operation": "send",
            "sendTo": "karlnolan@gmail.com",
            "subject": "={{ $('Load Pending Escalation').item.json.subject }}",
            "message": "={{ $('Load Pending Escalation').item.json.body }}",
            "options": {},
        },
        "id": nid(),
        "name": "Email Manager",
        "type": "n8n-nodes-base.gmail",
        "typeVersion": 2.1,
        "position": [x, y],
        "credentials": gmail_cred(),
    }


def patch_escalation_path(wf: dict, angry_y: int = 180) -> None:
    """Replace Format Escalation inline code and wire approval before email."""
    for node in wf["nodes"]:
        if node["name"] == "Format Escalation":
            node["parameters"]["jsCode"] = read_snippet("format-escalation.js")
            node["position"] = [400, angry_y]
        if node["name"] == "Email Manager":
            node["position"] = [880, angry_y - 40]

    names = {n["name"] for n in wf["nodes"]}
    if "Store Pending Escalation" not in names:
        wf["nodes"].append(code_node("Store Pending Escalation", 560, angry_y, "store-pending-escalation.js"))
    if "Send Approval Request" not in names:
        wf["nodes"].append(send_approval_node(720, angry_y))

    wf["connections"]["Format Escalation"] = {
        "main": [[{"node": "Store Pending Escalation", "type": "main", "index": 0}]]
    }
    wf["connections"]["Store Pending Escalation"] = {
        "main": [[{"node": "Send Approval Request", "type": "main", "index": 0}]]
    }
    wf["connections"]["Send Approval Request"] = {"main": [[]]}
    wf["connections"].pop("Email Manager", None)


def patch_telegram(wf: dict) -> None:
    patch_escalation_path(wf)

    names = {n["name"] for n in wf["nodes"]}
    if "Is Callback?" not in names:
        wf["nodes"].append({
            "parameters": {
                "conditions": {
                    "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                    "conditions": [
                        {
                            "leftValue": "={{ !!$json.body.callback_query }}",
                            "rightValue": True,
                            "operator": {"type": "boolean", "operation": "true"},
                        }
                    ],
                    "combinator": "and",
                },
                "options": {},
            },
            "id": nid(),
            "name": "Is Callback?",
            "type": "n8n-nodes-base.if",
            "typeVersion": 2.2,
            "position": [-640, 300],
        })

    callback_nodes = [
        code_node("Parse Telegram Callback", -400, 120, "parse-telegram-callback.js"),
        code_node("Load Pending Escalation", -160, 120, "load-pending-escalation.js"),
        {
            "parameters": {
                "conditions": {
                    "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                    "conditions": [
                        {
                            "leftValue": "={{ $json.action }}",
                            "rightValue": "approve",
                            "operator": {"type": "string", "operation": "equals"},
                        }
                    ],
                    "combinator": "and",
                },
                "options": {},
            },
            "id": nid(),
            "name": "Approve?",
            "type": "n8n-nodes-base.if",
            "typeVersion": 2.2,
            "position": [80, 120],
        },
        answer_callback_node("Answer Approved", 320, 40, "Approved — sending manager email"),
        answer_callback_node("Answer Denied", 320, 200, "Denied — manager email not sent"),
        {
            "parameters": {
                "chatId": "={{ $json.manager_chat_id }}",
                "text": "Escalation denied. Manager email was not sent.",
                "additionalFields": {"appendAttribution": False},
            },
            "id": nid(),
            "name": "Notify Denied",
            "type": "n8n-nodes-base.telegram",
            "typeVersion": 1.2,
            "position": [560, 200],
            "credentials": telegram_cred(),
            "onError": "continueRegularOutput",
        },
        email_manager_node(560, 40),
        delete_approval_message_node(720, 40),
    ]

    existing = {n["name"] for n in wf["nodes"]}
    for node in callback_nodes:
        if node["name"] not in existing:
            wf["nodes"].append(node)

    wf["connections"]["Telegram Inbound"] = {
        "main": [[{"node": "Is Callback?", "type": "main", "index": 0}]]
    }
    wf["connections"]["Is Callback?"] = {
        "main": [
            [{"node": "Parse Telegram Callback", "type": "main", "index": 0}],
            [{"node": "Map Telegram Input", "type": "main", "index": 0}],
        ]
    }
    wf["connections"]["Parse Telegram Callback"] = {
        "main": [[{"node": "Load Pending Escalation", "type": "main", "index": 0}]]
    }
    wf["connections"]["Load Pending Escalation"] = {
        "main": [[{"node": "Approve?", "type": "main", "index": 0}]]
    }
    wf["connections"]["Approve?"] = {
        "main": [
            [{"node": "Answer Approved", "type": "main", "index": 0}],
            [{"node": "Answer Denied", "type": "main", "index": 0}],
        ]
    }
    wf["connections"]["Answer Approved"] = {
        "main": [[{"node": "Email Manager", "type": "main", "index": 0}]]
    }
    wf["connections"]["Answer Denied"] = {
        "main": [[{"node": "Delete Approval Message", "type": "main", "index": 0}]]
    }
    wf["connections"]["Email Manager"] = {
        "main": [[{"node": "Delete Approval Message", "type": "main", "index": 0}]]
    }
    wf["connections"]["Delete Approval Message"] = {"main": [[]]}


def main() -> None:
    apply = ROOT / "scripts" / "apply_snippets.py"
    import importlib.util

    spec = importlib.util.spec_from_file_location("apply_snippets", apply)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    for fname, patcher in [
        ("property-support-telegram.json", patch_telegram),
        ("property-support-gmail.json", patch_escalation_path),
    ]:
        path = ROOT / "workflows" / fname
        wf = json.loads(path.read_text())
        patcher(wf)
        path.write_text(json.dumps(wf, indent=2) + "\n")
        mod.patch_workflow(path)
        print(f"Patched {fname}")


if __name__ == "__main__":
    main()
