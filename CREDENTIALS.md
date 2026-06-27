# n8n Property Support Demo — Credentials

Configure these in the n8n UI (**Settings → Credentials**) after first login.

## 1. OpenRouter API

| Field | Value |
|-------|-------|
| Credential type | **Header Auth** |
| Name | `OpenRouter API` |
| Header name | `Authorization` |
| Header value | `Bearer <YOUR_OPENROUTER_API_KEY>` |

Used by: `property-support-core` (Classify, Compose Reply, Manager Brief nodes).

Model: `google/gemini-2.5-flash` (set in workflow HTTP nodes; change there if needed).

## 2. Gmail OAuth

| Field | Value |
|-------|-------|
| Credential type | **Gmail OAuth2** |
| Name | `Gmail OAuth` |
| Client ID / Secret | From your downloaded Google OAuth JSON |

**Setup steps:**

1. In n8n, create Gmail OAuth2 credential.
2. Paste Client ID and Client Secret from your `credentials.json` (Google Cloud Console).
3. Click **Connect my account** and sign in as `karlnolancompany@gmail.com`.
4. Ensure Google Cloud OAuth app has scopes:
   - `https://www.googleapis.com/auth/gmail.modify` (drafts + send)
   - `https://www.googleapis.com/auth/gmail.readonly` (trigger)

**Gmail filter (in Gmail settings):**

- Create filter: **To:** `karlnolancompany@gmail.com`
- Optional: apply label `support-demo`

## 3. Telegram Bot

| Field | Value |
|-------|-------|
| Credential type | **Telegram API** |
| Name | `Telegram Bot` |
| Access Token | Your BotFather token |

Used by: `property-support-telegram` trigger and reply nodes.

## 4. Link credentials to workflows

After importing workflows, open each workflow and re-select credentials on nodes showing a warning:

- **property-support-core** — OpenRouter API on all HTTP Request nodes
- **property-support-gmail** — Gmail OAuth on trigger, draft, and manager email nodes
- **property-support-telegram** — Telegram Bot + Gmail OAuth (manager escalation email)

## 5. Activate order

1. Import and configure **property-support-core** (leave inactive — sub-workflow only)
2. Import **property-support-gmail** — verify Execute Workflow node finds `property-support-core` by name
3. Import **property-support-telegram** — same check
4. Set `WEBHOOK_URL` / `N8N_PUBLIC_HOST` correctly (see README), then activate Telegram workflow
5. Activate Gmail workflow last

**Never commit** OAuth JSON, OpenRouter keys, or Telegram tokens to git.
