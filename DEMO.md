# Portfolio Demo Script — Smart Property Support

Use this copy on **ai-development.ie** and when walking prospects through the demo.

## Elevator pitch

> This is a self-hosted n8n workflow that acts as a smart property support agent. Customers contact us by **email** or **Telegram**. The workflow classifies sentiment, looks up live Daft.ie listings, drafts or sends a reply, and escalates angry contacts to a manager with an AI-generated summary and suggested solutions — all with human-in-the-loop on email.

## Try it live

### Email channel

1. Send an email **To:** `karlnolancompany@gmail.com`
2. Include a Daft listing URL or ask e.g. *"What 3-bed homes are for sale in Rathmines under €500k?"*
3. Check the **Drafts** folder on that Gmail account — a reply is waiting for human review before send

**Angry test:**  
Subject: *"TERRIBLE SERVICE"* — body complaining about a missed viewing plus a property question. You should get a draft reply **and** an escalation email at `karlnolan@gmail.com` with issue summary + 3 suggested solutions.

### Telegram channel

1. Open the demo bot: **@n8n_karl_local_bot**
2. Send a message (e.g. a property search or an angry test message)
3. Replies are **instant** (no draft). Angry messages trigger manager escalation email.

If Telegram stops responding after a deploy, run on the VPS: `bash /opt/n8n/scripts/fix-telegram-webhook.sh`

## Disclaimer (show on portfolio page)

- **Rathmines Property Partners** is a fictional agency for demonstration purposes.
- Property data is fetched live from Daft.ie for illustration. **Daft often blocks automated HTTP requests** (403 / “Service Unavailable”) — this is not an n8n credential problem. The workflow continues and the reply explains that live data could not be fetched.
- Email replies are **drafts only** — a human always reviews before sending.
- Automated replies are powered by OpenRouter; verify facts before acting on them.

## Suggested portfolio section (markdown)

```markdown
### Smart Property Support (n8n demo)

Self-hosted workflow automation showcasing:

- **Multi-channel intake** — Gmail + Telegram
- **Sentiment triage** — angry customers escalated with AI summary + suggested solutions
- **Live property lookup** — Daft.ie listing URLs and natural-language search
- **Human-in-the-loop** — email drafts, not auto-send

**Email demo:** karlnolancompany@gmail.com (draft reply in inbox)  
**Telegram demo:** @YOUR_BOT_USERNAME

Built with n8n, OpenRouter, Docker, and Cloudflare Tunnel on a Hetzner VPS.
```

## Test checklist

- [ ] Normal property URL question (email) → draft with listing details
- [ ] Property search question (Telegram) → instant reply with top results
- [ ] General question → polite general answer
- [ ] Angry email → draft + manager email with summary and 3 solutions
- [ ] Angry Telegram → instant reply + manager email
- [ ] Scrape failure → graceful message (use invalid URL)

## Fictional persona

**Agency name:** Rathmines Property Partners  
**Tone:** Professional, warm, Irish estate agency  
**Manager:** karlnolan@gmail.com
