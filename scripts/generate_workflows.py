#!/usr/bin/env python3
"""Generate importable n8n workflow JSON for the property support demo."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNIPPETS = ROOT / "scripts" / "snippets"
OUT = ROOT / "workflows"
WORKFLOW_IDS = json.loads((ROOT / "scripts" / "workflow_ids.json").read_text())
CREDENTIALS = json.loads((ROOT / "scripts" / "credentials.json").read_text())


def nid() -> str:
    return str(uuid.uuid4())


def read_snippet(name: str) -> str:
    return (SNIPPETS / name).read_text()


def code_node(name: str, x: int, y: int, js_file: str) -> dict:
    return {
        "parameters": {"jsCode": read_snippet(js_file)},
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [x, y],
    }


def http_openrouter(name: str, x: int, y: int, system: str, user_body_expr: str, json_mode: bool = True, max_tokens: int = 1024) -> dict:
    rf = ', "response_format": {"type": "json_object"}' if json_mode else ""
    json_body = (
        "={{ { "
        f'"model": "google/gemini-2.5-flash", '
        f'"max_tokens": {max_tokens}, '
        f'"messages": [{{"role": "system", "content": {json.dumps(system)}}}, '
        f'{{"role": "user", "content": {user_body_expr}}}]{rf} '
        "} }}"
    )
    return {
        "parameters": {
            "method": "POST",
            "url": "https://openrouter.ai/api/v1/chat/completions",
            "authentication": "predefinedCredentialType",
            "nodeCredentialType": "openRouterApi",
            "sendHeaders": True,
            "headerParameters": {
                "parameters": [
                    {"name": "HTTP-Referer", "value": "https://ai-development.ie"},
                    {"name": "X-Title", "value": "Property Support Demo"},
                ]
            },
            "sendBody": True,
            "specifyBody": "json",
            "jsonBody": json_body,
            "options": {},
        },
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2,
        "position": [x, y],
        "credentials": {"openRouterApi": CREDENTIALS["openRouterApi"]},
    }


DAFT_HEADERS = [
    {
        "name": "User-Agent",
        "value": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    },
    {"name": "Accept", "value": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"},
    {"name": "Accept-Language", "value": "en-IE,en;q=0.9"},
    {"name": "Referer", "value": "https://www.daft.ie/"},
]

DAFT_FETCH_OPTIONS = {
    "response": {"response": {"fullResponse": False, "neverError": True}},
    "timeout": 15000,
}


def daft_http_node(name: str, x: int, y: int, url_expr: str) -> dict:
    return {
        "parameters": {
            "url": url_expr,
            "options": DAFT_FETCH_OPTIONS,
            "sendHeaders": True,
            "headerParameters": {"parameters": DAFT_HEADERS},
        },
        "id": nid(),
        "name": name,
        "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2,
        "position": [x, y],
        "onError": "continueRegularOutput",
    }


def build_core() -> dict:
    nodes = []
    connections: dict = {}

    def connect(from_name: str, to_name: str, output_index: int = 0, input_index: int = 0):
        connections.setdefault(from_name, {"main": []})
        while len(connections[from_name]["main"]) <= output_index:
            connections[from_name]["main"].append([])
        connections[from_name]["main"][output_index].append(
            {"node": to_name, "type": "main", "index": input_index}
        )

    trigger = {
        "parameters": {
            "inputSource": "workflowInputs",
            "workflowInputs": {
                "values": [
                    {"name": "channel", "type": "string"},
                    {"name": "sender_id", "type": "string"},
                    {"name": "sender_label", "type": "string"},
                    {"name": "message_body", "type": "string"},
                    {"name": "thread_id", "type": "string"},
                    {"name": "message_id", "type": "string"},
                    {"name": "chat_id", "type": "string"},
                ]
            },
            "returnOutput": "lastRunOnly",
        },
        "id": nid(),
        "name": "When Called",
        "type": "n8n-nodes-base.executeWorkflowTrigger",
        "typeVersion": 1.1,
        "position": [-1200, 300],
    }
    set_input = {
        "parameters": {
            "assignments": {
                "assignments": [
                    {"id": nid(), "name": "channel", "value": "={{ $json.channel }}", "type": "string"},
                    {"id": nid(), "name": "sender_id", "value": "={{ $json.sender_id }}", "type": "string"},
                    {"id": nid(), "name": "sender_label", "value": "={{ $json.sender_label }}", "type": "string"},
                    {"id": nid(), "name": "message_body", "value": "={{ $json.message_body }}", "type": "string"},
                    {"id": nid(), "name": "thread_id", "value": "={{ $json.thread_id || '' }}", "type": "string"},
                    {"id": nid(), "name": "message_id", "value": "={{ $json.message_id || '' }}", "type": "string"},
                    {"id": nid(), "name": "chat_id", "value": "={{ $json.chat_id || '' }}", "type": "string"},
                    {"id": nid(), "name": "original_message", "value": "={{ $json.message_body }}", "type": "string"},
                ]
            },
            "options": {},
        },
        "id": nid(),
        "name": "Set Input",
        "type": "n8n-nodes-base.set",
        "typeVersion": 3.4,
        "position": [-960, 300],
    }

    classify_system = (
        "You classify customer messages for Rathmines Property Partners, a fictional Irish estate agency demo. "
        "Return JSON only with keys: sentiment (angry|not_angry), query_type (listing_url|property_search|general), "
        "listing_url (string or null), search_query (string or null), confidence (0-1). "
        "Default sentiment to not_angry. Mark angry ONLY for clear frustration, service complaints, hostility, or repeated failed contact — "
        "NOT for straightforward property searches, location/price questions, /start, or neutral requests. "
        "Extract daft.ie listing URLs when present. For property_search, normalize location and criteria into search_query."
    )
    classify = http_openrouter(
        "Classify Message",
        -720,
        300,
        classify_system,
        "$json.message_body",
        max_tokens=512,
    )

    parse_classify = code_node("Parse Classify", -480, 300, "parse-classify.js")

    switch = {
        "parameters": {
            "rules": {
                "values": [
                    {
                        "conditions": {
                            "options": {"caseSensitive": False, "leftValue": "", "typeValidation": "strict"},
                            "conditions": [
                                {
                                    "leftValue": "={{ $json.query_type }}",
                                    "rightValue": "listing_url",
                                    "operator": {"type": "string", "operation": "equals"},
                                }
                            ],
                            "combinator": "and",
                        },
                        "renameOutput": True,
                        "outputKey": "listing_url",
                    },
                    {
                        "conditions": {
                            "options": {"caseSensitive": False, "leftValue": "", "typeValidation": "strict"},
                            "conditions": [
                                {
                                    "leftValue": "={{ $json.query_type }}",
                                    "rightValue": "property_search",
                                    "operator": {"type": "string", "operation": "equals"},
                                }
                            ],
                            "combinator": "and",
                        },
                        "renameOutput": True,
                        "outputKey": "property_search",
                    },
                ]
            },
            "options": {"fallbackOutput": "extra"},
        },
        "id": nid(),
        "name": "Route Query Type",
        "type": "n8n-nodes-base.switch",
        "typeVersion": 3.2,
        "position": [-240, 300],
    }

    fetch_listing = daft_http_node("Fetch Listing", 0, 120, "={{ $json.listing_url }}")
    parse_listing = code_node("Parse Listing HTML", 240, 120, "parse-listing-html.js")

    build_search_url = {
        "parameters": {
            "jsCode": """
const q = ($input.first().json.search_query || 'Dublin').trim();
const encoded = encodeURIComponent(q);
const url = `https://www.daft.ie/property-for-sale/ireland?ad_type=sale&source=page&query=${encoded}`;
return [{ json: { ...$input.first().json, search_url: url } }];
""".strip(),
        },
        "id": nid(),
        "name": "Build Search URL",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [0, 300],
    }
    fetch_search = daft_http_node("Fetch Search", 240, 300, "={{ $json.search_url }}")
    parse_search = code_node("Parse Search HTML", 480, 300, "parse-search-html.js")

    general_data = {
        "parameters": {
            "jsCode": """
const input = $input.first().json;
return [{ json: { ...input, property_data: { source: 'general', scrape_ok: false } } }];
""".strip(),
        },
        "id": nid(),
        "name": "General Query",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [0, 480],
    }

    merge = None  # branches converge directly at Compose Reply

    compose_system = (
        "You are a helpful agent for Rathmines Property Partners (fictional Irish estate agency demo). "
        "Write a concise, polite customer reply. Use property_data when scrape_ok is true. "
        "If scrape failed, say you could not fetch live Daft.ie data and answer generally. "
        "Return JSON: { \"reply_body\": \"...\" }"
    )
    compose = http_openrouter(
        "Compose Reply",
        720,
        300,
        compose_system,
        'JSON.stringify({ message: $json.message_body, property_data: $json.property_data })',
        max_tokens=1500,
    )

    parse_reply = code_node("Parse Reply", 960, 300, "parse-reply.js")

    if_angry = {
        "parameters": {
            "conditions": {
                "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                "conditions": [
                    {
                        "leftValue": "={{ $json.sentiment }}",
                        "rightValue": "angry",
                        "operator": {"type": "string", "operation": "equals"},
                    }
                ],
                "combinator": "and",
            },
            "options": {},
        },
        "id": nid(),
        "name": "Is Angry?",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2.2,
        "position": [1440, 300],
    }

    brief_system = (
        "You brief a manager about an angry customer contact for Rathmines Property Partners. "
        "Return JSON: issue_summary (2-3 sentences), customer_sentiment_note, suggested_solutions (array of 3 strings), urgency (high|medium)."
    )
    manager_brief = http_openrouter(
        "Manager Brief",
        1440,
        180,
        brief_system,
        'JSON.stringify({ sender: $json.sender_label, channel: $json.channel, message: $json.original_message, reply_sent: $json.reply_body })',
        max_tokens=800,
    )

    parse_brief = {
        "parameters": {
            "jsCode": """
const item = $input.first().json;
const content = item.choices?.[0]?.message?.content ?? '{}';
let brief = {};
try { brief = JSON.parse(content); } catch { brief = {}; }
const base = $('Parse Reply').first().json;
return [{ json: { ...base, manager_brief: brief } }];
""".strip(),
        },
        "id": nid(),
        "name": "Parse Manager Brief",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [1920, 180],
    }

    passthrough = {
        "parameters": {
            "jsCode": "return [{ json: { ...$input.first().json, manager_brief: null } }];",
        },
        "id": nid(),
        "name": "No Escalation",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [1680, 420],
    }

    final_merge = {
        "parameters": {"mode": "append"},
        "id": nid(),
        "name": "Final Output",
        "type": "n8n-nodes-base.merge",
        "typeVersion": 3,
        "position": [2160, 300],
    }

    nodes = [
        trigger,
        set_input,
        classify,
        parse_classify,
        switch,
        fetch_listing,
        parse_listing,
        build_search_url,
        fetch_search,
        parse_search,
        general_data,
        compose,
        parse_reply,
        if_angry,
        manager_brief,
        parse_brief,
        passthrough,
        final_merge,
    ]

    connect("When Called", "Set Input")
    connect("Set Input", "Classify Message")
    connect("Classify Message", "Parse Classify")
    connect("Parse Classify", "Route Query Type")
    connect("Route Query Type", "Fetch Listing", 0)
    connect("Route Query Type", "Build Search URL", 1)
    connect("Route Query Type", "General Query", 2)
    connect("Fetch Listing", "Parse Listing HTML")
    connect("Parse Listing HTML", "Compose Reply")
    connect("Build Search URL", "Fetch Search")
    connect("Fetch Search", "Parse Search HTML")
    connect("Parse Search HTML", "Compose Reply")
    connect("General Query", "Compose Reply")
    connect("Compose Reply", "Parse Reply")
    connect("Parse Reply", "Is Angry?")
    connect("Is Angry?", "Manager Brief", 0)
    connect("Is Angry?", "No Escalation", 1)
    connect("Manager Brief", "Parse Manager Brief")
    connect("Parse Manager Brief", "Final Output", 0, 0)
    connect("No Escalation", "Final Output", 0, 1)

    return {
        "id": WORKFLOW_IDS["property-support-core"],
        "name": "property-support-core",
        "nodes": nodes,
        "connections": connections,
        "active": False,
        "settings": {"executionOrder": "v1"},
        "versionId": nid(),
        "meta": {"templateCredsSetupCompleted": False},
        "tags": [{"name": "property-support"}],
    }


def build_gmail() -> dict:
    nodes = []
    connections: dict = {}

    def connect(a, b, o=0, i=0):
        connections.setdefault(a, {"main": []})
        while len(connections[a]["main"]) <= o:
            connections[a]["main"].append([])
        connections[a]["main"][o].append({"node": b, "type": "main", "index": i})

    trigger = {
        "parameters": {
            "pollTimes": {"item": [{"mode": "everyMinute"}]},
            "filters": {"q": "to:karlnolancompany@gmail.com"},
        },
        "id": nid(),
        "name": "Gmail Trigger",
        "type": "n8n-nodes-base.gmailTrigger",
        "typeVersion": 1.2,
        "position": [-800, 300],
        "credentials": {"gmailOAuth2": {"id": "GMAIL_CREDENTIAL_ID", "name": "Gmail OAuth"}},
    }

    map_email = {
        "parameters": {
            "assignments": {
                "assignments": [
                    {"id": nid(), "name": "channel", "value": "email", "type": "string"},
                    {"id": nid(), "name": "sender_id", "value": "={{ $json.from.value[0].address }}", "type": "string"},
                    {"id": nid(), "name": "sender_label", "value": "={{ $json.from.value[0].name || $json.from.value[0].address }}", "type": "string"},
                    {"id": nid(), "name": "message_body", "value": "={{ $json.snippet || $json.text || '' }}", "type": "string"},
                    {"id": nid(), "name": "thread_id", "value": "={{ $json.threadId }}", "type": "string"},
                    {"id": nid(), "name": "message_id", "value": "={{ $json.id }}", "type": "string"},
                ]
            },
            "options": {},
        },
        "id": nid(),
        "name": "Map Email Input",
        "type": "n8n-nodes-base.set",
        "typeVersion": 3.4,
        "position": [-560, 300],
    }

    exec_core = {
        "parameters": {
            "workflowId": {
                "__rl": True,
                "mode": "name",
                "value": "property-support-core",
            },
            "options": {},
        },
        "id": nid(),
        "name": "Run Core",
        "type": "n8n-nodes-base.executeWorkflow",
        "typeVersion": 1.2,
        "position": [-320, 300],
    }

    create_draft = {
        "parameters": {
            "resource": "draft",
            "operation": "create",
            "subject": "={{ 'Re: ' + ($('Gmail Trigger').item.json.subject || 'Your enquiry') }}",
            "message": "={{ $json.reply_body }}",
            "options": {"threadId": "={{ $('Gmail Trigger').item.json.threadId }}"},
        },
        "id": nid(),
        "name": "Create Draft",
        "type": "n8n-nodes-base.gmail",
        "typeVersion": 2.1,
        "position": [-80, 300],
        "credentials": {"gmailOAuth2": {"id": "GMAIL_CREDENTIAL_ID", "name": "Gmail OAuth"}},
    }

    if_angry = {
        "parameters": {
            "conditions": {
                "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                "conditions": [
                    {
                        "leftValue": "={{ $('Run Core').item.json.sentiment }}",
                        "rightValue": "angry",
                        "operator": {"type": "string", "operation": "equals"},
                    }
                ],
                "combinator": "and",
            },
            "options": {},
        },
        "id": nid(),
        "name": "Angry?",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2.2,
        "position": [160, 300],
    }

    format_escalation = {
        "parameters": {
            "jsCode": """
const core = $('Run Core').first().json;
const brief = core.manager_brief || {};
const solutions = (brief.suggested_solutions || []).map((s, i) => `${i + 1}. ${s}`).join('\\n');
const body = [
  `From: ${core.sender_label}`,
  `Channel: ${core.channel}`,
  '',
  'Original message:',
  core.original_message,
  '',
  'Issue summary:',
  brief.issue_summary || 'n/a',
  '',
  'Why flagged angry:',
  brief.customer_sentiment_note || 'n/a',
  '',
  'Suggested solutions:',
  solutions || 'n/a',
  '',
  'Note: Customer already received an automated reply. Please follow up personally.',
].join('\\n');
return [{
  json: {
    subject: `[ESCALATION] Angry customer — ${core.sender_label} via ${core.channel}`,
    body,
  },
}];
""".strip(),
        },
        "id": nid(),
        "name": "Format Escalation",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [400, 180],
    }

    send_manager = {
        "parameters": {
            "resource": "message",
            "operation": "send",
            "sendTo": "karlnolan@gmail.com",
            "subject": "={{ $json.subject }}",
            "message": "={{ $json.body }}",
            "options": {},
        },
        "id": nid(),
        "name": "Email Manager",
        "type": "n8n-nodes-base.gmail",
        "typeVersion": 2.1,
        "position": [640, 180],
        "credentials": {"gmailOAuth2": {"id": "GMAIL_CREDENTIAL_ID", "name": "Gmail OAuth"}},
    }

    nodes = [trigger, map_email, exec_core, create_draft, if_angry, format_escalation, send_manager]
    connect("Gmail Trigger", "Map Email Input")
    connect("Map Email Input", "Run Core")
    connect("Run Core", "Create Draft")
    connect("Run Core", "Angry?")
    connect("Angry?", "Format Escalation", 0)
    connect("Format Escalation", "Email Manager")

    return {
        "id": WORKFLOW_IDS["property-support-gmail"],
        "name": "property-support-gmail",
        "nodes": nodes,
        "connections": connections,
        "active": False,
        "settings": {"executionOrder": "v1"},
        "versionId": nid(),
        "meta": {"templateCredsSetupCompleted": False},
        "tags": [{"name": "property-support"}],
    }


def build_telegram() -> dict:
    nodes = []
    connections: dict = {}

    def connect(a, b, o=0, i=0):
        connections.setdefault(a, {"main": []})
        while len(connections[a]["main"]) <= o:
            connections[a]["main"].append([])
        connections[a]["main"][o].append({"node": b, "type": "main", "index": i})

    trigger = {
        "parameters": {"updates": ["message"]},
        "id": nid(),
        "name": "Telegram Trigger",
        "type": "n8n-nodes-base.telegramTrigger",
        "typeVersion": 1.2,
        "position": [-800, 300],
        "credentials": {"telegramApi": {"id": "TELEGRAM_CREDENTIAL_ID", "name": "Telegram Bot"}},
    }

    map_tg = {
        "parameters": {
            "assignments": {
                "assignments": [
                    {"id": nid(), "name": "channel", "value": "telegram", "type": "string"},
                    {"id": nid(), "name": "sender_id", "value": "={{ $json.message.from.id }}", "type": "string"},
                    {
                        "id": nid(),
                        "name": "sender_label",
                        "value": "={{ $json.message.from.username ? '@' + $json.message.from.username : ($json.message.from.first_name || 'Telegram user') }}",
                        "type": "string",
                    },
                    {"id": nid(), "name": "message_body", "value": "={{ $json.message.text }}", "type": "string"},
                    {"id": nid(), "name": "chat_id", "value": "={{ $json.message.chat.id }}", "type": "string"},
                ]
            },
            "options": {},
        },
        "id": nid(),
        "name": "Map Telegram Input",
        "type": "n8n-nodes-base.set",
        "typeVersion": 3.4,
        "position": [-560, 300],
    }

    exec_core = {
        "parameters": {
            "workflowId": {"__rl": True, "mode": "name", "value": "property-support-core"},
            "options": {},
        },
        "id": nid(),
        "name": "Run Core",
        "type": "n8n-nodes-base.executeWorkflow",
        "typeVersion": 1.2,
        "position": [-320, 300],
    }

    reply = {
        "parameters": {
            "chatId": "={{ $('Map Telegram Input').item.json.chat_id }}",
            "text": "={{ $json.reply_body }}",
            "additionalFields": {},
        },
        "id": nid(),
        "name": "Send Telegram Reply",
        "type": "n8n-nodes-base.telegram",
        "typeVersion": 1.2,
        "position": [-80, 300],
        "credentials": {"telegramApi": {"id": "TELEGRAM_CREDENTIAL_ID", "name": "Telegram Bot"}},
    }

    if_angry = {
        "parameters": {
            "conditions": {
                "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                "conditions": [
                    {
                        "leftValue": "={{ $('Run Core').item.json.sentiment }}",
                        "rightValue": "angry",
                        "operator": {"type": "string", "operation": "equals"},
                    }
                ],
                "combinator": "and",
            },
            "options": {},
        },
        "id": nid(),
        "name": "Angry?",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2.2,
        "position": [160, 300],
    }

    format_escalation = {
        "parameters": {
            "jsCode": """
const core = $('Run Core').first().json;
const brief = core.manager_brief || {};
const solutions = (brief.suggested_solutions || []).map((s, i) => `${i + 1}. ${s}`).join('\\n');
const body = [
  `From: ${core.sender_label}`,
  `Channel: ${core.channel}`,
  '',
  'Original message:',
  core.original_message,
  '',
  'Issue summary:',
  brief.issue_summary || 'n/a',
  '',
  'Why flagged angry:',
  brief.customer_sentiment_note || 'n/a',
  '',
  'Suggested solutions:',
  solutions || 'n/a',
  '',
  'Note: Customer already received an automated reply. Please follow up personally.',
].join('\\n');
return [{
  json: {
    subject: `[ESCALATION] Angry customer — ${core.sender_label} via ${core.channel}`,
    body,
  },
}];
""".strip(),
        },
        "id": nid(),
        "name": "Format Escalation",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [400, 180],
    }

    send_manager = {
        "parameters": {
            "resource": "message",
            "operation": "send",
            "sendTo": "karlnolan@gmail.com",
            "subject": "={{ $json.subject }}",
            "message": "={{ $json.body }}",
            "options": {},
        },
        "id": nid(),
        "name": "Email Manager",
        "type": "n8n-nodes-base.gmail",
        "typeVersion": 2.1,
        "position": [640, 180],
        "credentials": {"gmailOAuth2": {"id": "GMAIL_CREDENTIAL_ID", "name": "Gmail OAuth"}},
    }

    nodes = [trigger, map_tg, exec_core, reply, if_angry, format_escalation, send_manager]
    connect("Telegram Trigger", "Map Telegram Input")
    connect("Map Telegram Input", "Run Core")
    connect("Run Core", "Send Telegram Reply")
    connect("Run Core", "Angry?")
    connect("Angry?", "Format Escalation", 0)
    connect("Format Escalation", "Email Manager")

    return {
        "id": WORKFLOW_IDS["property-support-telegram"],
        "name": "property-support-telegram",
        "nodes": nodes,
        "connections": connections,
        "active": False,
        "settings": {"executionOrder": "v1"},
        "versionId": nid(),
        "meta": {"templateCredsSetupCompleted": False},
        "tags": [{"name": "property-support"}],
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for builder, filename in [
        (build_core, "property-support-core.json"),
        (build_gmail, "property-support-gmail.json"),
        (build_telegram, "property-support-telegram.json"),
    ]:
        path = OUT / filename
        path.write_text(json.dumps(builder(), indent=2) + "\n")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
