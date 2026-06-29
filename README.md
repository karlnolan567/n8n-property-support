# n8n Smart Property Support Demo

Portfolio demo: fictional Irish estate agency (**Rathmines Property Partners**) with Gmail draft replies, Telegram instant replies, AI property search assistance, and angry-customer escalation to `karlnolan@gmail.com` — gated by a Telegram **Approve / Deny** prompt before any manager email is sent.

## Stack

- **n8n** — `docker.n8n.io/n8nio/n8n` (isolated Docker Compose stack)
- **Cloudflare Tunnel** — quick `trycloudflare.com` URL (upgrade to named tunnel later)
- **OpenRouter** — LLM (no LangChain)
- **VPS** — `178.104.254.165` at `/opt/n8n`

## Quick deploy

```bash
cd tier1/n8n-property-support
cp .env.example .env   # edit passwords locally if desired
./scripts/deploy.sh
```

Then on the VPS:

```bash
ssh root@178.104.254.165
cd /opt/n8n
docker compose logs cloudflared | grep trycloudflare
# Copy hostname into .env → N8N_PUBLIC_HOST=xxxx.trycloudflare.com
docker compose up -d
./scripts/import-workflows.sh
```

Imports **update the same three workflows in place** (stable IDs in `scripts/workflow_ids.json`). The import script removes any older duplicates with the same name first.

Open `https://<N8N_PUBLIC_HOST>`, log in with basic auth, complete [CREDENTIALS.md](CREDENTIALS.md), then activate workflows.

## Workflows

| File | Purpose |
|------|---------|
| `workflows/property-support-core.json` | Sub-workflow: classify → LLM property reply → manager brief |
| `workflows/property-support-gmail.json` | Gmail trigger → draft reply → angry escalation approval |
| `workflows/property-support-telegram.json` | Telegram trigger → instant reply → angry escalation approval |
| `workflows/property-support-telegram-send.json` | `/send` command → Gmail approval in support inbox → email to manager |

Regenerate workflow JSON after editing snippets:

```bash
python3 scripts/apply_snippets.py   # patch Code nodes in exported workflows
# or, to pull live credential links from n8n first:
./scripts/export-workflows.sh
```

`workflows/*.json` are normalized **n8n exports** (credential IDs match your VPS). Re-import updates in place — see `scripts/workflow_ids.json`.

Legacy full regen (avoid — drops credential links):

```bash
python3 scripts/generate_workflows.py
```

## Architecture

```mermaid
flowchart TB
  subgraph channels["Inbound channels"]
    TG["Telegram Webhook"]
    GM["Gmail Trigger"]
  end

  subgraph telegram["property-support-telegram"]
    T1["Telegram Inbound"] --> T2["Map Input"] --> T3["Run Core"]
    T3 --> T4["Sanitize Reply"] --> T5["Send Telegram Reply"]
    T3 --> T6{"Angry?"}
    T6 -->|yes| T7["Format Escalation"] --> T7a["Store Pending"] --> T7b["Telegram Approve/Deny"]
    T7b -->|approve| T8["Email Manager"]
  end

  subgraph gmail["property-support-gmail"]
    G1["Gmail Trigger"] --> G2["Map Input"] --> G3["Run Core"]
    G3 --> G4["Create Draft"]
    G3 --> G5{"Angry?"}
    G5 -->|yes| G6["Format Escalation"] --> G6a["Store Pending"] --> G6b["Telegram Approve/Deny"]
    G6b -->|approve| G7["Email Manager"]
  end

  subgraph core["property-support-core"]
    C1["Validate"] --> C2["Set Input"] --> C3["Classify"] --> C4["Parse Classify"]
    C4 --> C5["Prepare Compose"] --> C6["Compose Reply"] --> C7["Parse Reply"]
    C7 --> C8{"Is Angry?"}
    C8 -->|yes| C9["Manager Brief"] --> C10["Final Output"]
    C8 -->|no| C11["No Escalation"] --> C10
  end

  TG --> T1
  GM --> G1
  T3 -.-> core
  G3 -.-> core
  T5 --> TG
  G4 --> GM
  T8 & G7 --> MGR["karlnolan@gmail.com"]
  C3 & C6 & C9 -.-> OR["OpenRouter / Gemini"]
```

Full editable source: [diagrams/property-support-flow.mmd](diagrams/property-support-flow.mmd)

```
Gmail (karlnolancompany@gmail.com)  ──┐
                                      ├──► property-support-core ──► OpenRouter (classify + reply)
Telegram bot                         ──┘         │
                                                  ├─► Gmail draft (email)
                                                  ├─► Telegram reply
                                                  └─► Telegram approve/deny → manager email if approved (karlnolan@gmail.com)
```

## Cloudflare Tunnel phases

**Phase 1 (now):** Quick tunnel — URL from `docker compose logs cloudflared`. Update `N8N_PUBLIC_HOST` and restart n8n when it changes.

**Phase 2:** Named tunnel + `n8n.ai-development.ie` — see `docker-compose.yml` comments in plan docs.

## Isolation from website

This stack lives in `/opt/n8n`, separate from `/opt/ai_ivr` (AI Assessment). No shared compose file; n8n is not bound to public ports (only `cloudflared` exposes HTTPS).

## Demo script

See [DEMO.md](DEMO.md) for portfolio page copy and test scenarios.
