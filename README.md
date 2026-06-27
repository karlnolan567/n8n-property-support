# n8n Smart Property Support Demo

Portfolio demo: fictional Irish estate agency (**Rathmines Property Partners**) with Gmail draft replies, Telegram instant replies, live Daft.ie scraping, and angry-customer escalation to `karlnolan@gmail.com`.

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
| `workflows/property-support-core.json` | Sub-workflow: classify → Daft scrape → compose reply → manager brief |
| `workflows/property-support-gmail.json` | Gmail trigger → draft reply → angry escalation |
| `workflows/property-support-telegram.json` | Telegram trigger → instant reply → angry escalation |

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

```
Gmail (karlnolancompany@gmail.com)  ──┐
                                      ├──► property-support-core ──► OpenRouter + Daft scrape
Telegram bot                         ──┘         │
                                                  ├─► Gmail draft (email)
                                                  ├─► Telegram reply
                                                  └─► Manager email if angry (karlnolan@gmail.com)
```

## Cloudflare Tunnel phases

**Phase 1 (now):** Quick tunnel — URL from `docker compose logs cloudflared`. Update `N8N_PUBLIC_HOST` and restart n8n when it changes.

**Phase 2:** Named tunnel + `n8n.ai-development.ie` — see `docker-compose.yml` comments in plan docs.

## Isolation from website

This stack lives in `/opt/n8n`, separate from `/opt/ai_ivr` (AI Assessment). No shared compose file; n8n is not bound to public ports (only `cloudflared` exposes HTTPS).

## Demo script

See [DEMO.md](DEMO.md) for portfolio page copy and test scenarios.
