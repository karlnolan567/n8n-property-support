# Portfolio Demo Script — Smart Property Support

Use this copy on **ai-development.ie** and when walking prospects through the demo.

## Elevator pitch

> This is a self-hosted n8n workflow that acts as a smart property support agent. Customers contact us by **email** or **Telegram**. The workflow classifies intent and sentiment, answers property search questions with AI, drafts or sends a reply, and escalates angry contacts to a manager with an AI-generated summary and suggested solutions — with **Telegram approve/deny** before any escalation email is sent.

## Try it live

### Email channel

1. Send an email **To:** `karlnolancompany@gmail.com`
2. Include a Daft listing URL or ask e.g. *"What 3-bed homes are for sale in Rathmines under €500k?"*
3. Check the **Drafts** folder on that Gmail account — a reply is waiting for human review before send

**Angry test:**  
Subject: *"TERRIBLE SERVICE"* — body complaining about a missed viewing plus a property question. You should get a draft reply **and** a Telegram approval request (see below) before any manager email is sent.

### Telegram channel

1. Open the demo bot: **@n8n_karl_local_bot**
2. Send a message (e.g. a property search or an angry test message)
3. Replies are **instant** (no draft). Angry messages trigger a **Telegram approval request** to the manager with the full escalation email preview and **Approve / Deny** buttons — the manager email is only sent if you tap Approve.

**`/send` test:**  
Send `/send Hello from Telegram` — the bot queues an approval email in `karlnolancompany@gmail.com`. Reply **APPROVE** or **DENY** from that inbox; on approve the message is sent to `karlnolan@gmail.com` and you get a Telegram confirmation.

If Telegram stops responding after a deploy, run on the VPS: `bash /opt/n8n/scripts/fix-telegram-webhook.sh`

## Disclaimer (show on portfolio page)

- **Rathmines Property Partners** is a fictional agency for demonstration purposes.
- Property search answers are **AI-generated** (Gemini via OpenRouter), not live portal listings. Illustrative examples may be shown; verify on Daft.ie or MyHome.ie before acting.
- Email replies are **drafts only** — a human always reviews before sending.
- Automated replies are powered by OpenRouter; verify facts before acting on them.

## Suggested portfolio section (markdown)

```markdown
### Smart Property Support (n8n demo)

Self-hosted workflow automation showcasing:

- **Multi-channel intake** — Gmail + Telegram
- **Sentiment triage** — angry customers escalated with AI summary + suggested solutions
- **AI property search** — natural-language location/price questions answered by LLM with Irish market context
- **Human-in-the-loop** — email drafts, not auto-send

**Email demo:** karlnolancompany@gmail.com (draft reply in inbox)  
**Telegram demo:** @YOUR_BOT_USERNAME

Built with n8n, OpenRouter, Docker, and Cloudflare Tunnel on a Hetzner VPS.
```

## Test checklist

- [ ] Normal property URL question (email) → draft with helpful reply
- [ ] Property search question (Telegram) → instant reply with helpful guidance
- [ ] General question → polite general answer
- [ ] Angry email → draft + Telegram approval request (Approve sends manager email; Deny skips)
- [ ] Angry Telegram → instant reply + Telegram approval request
- [ ] Tap **Deny** on approval → no manager email; approval message removed from Telegram
- [ ] Tap **Approve** on approval → manager email at karlnolan@gmail.com
- [ ] `/send Hello from Telegram` → Gmail approval in karlnolancompany@gmail.com; reply APPROVE → email delivered to karlnolan@gmail.com; reply DENY → Telegram notified, no email sent

## Fictional persona

**Agency name:** Rathmines Property Partners  
**Tone:** Professional, warm, Irish estate agency  
**Manager:** karlnolan@gmail.com
