### Smart Property Support (n8n demo)

Self-hosted workflow automation showcasing:

- **Multi-channel intake** — Gmail + Telegram
- **Sentiment triage** — angry customers escalated with AI summary + suggested solutions
- **Live property lookup** — Daft.ie listing URLs and natural-language search
- **Human-in-the-loop** — email drafts, not auto-send

**Email demo:** karlnolancompany@gmail.com (draft reply in inbox)  
**Telegram demo:** @YOUR_BOT_USERNAME *(set after BotFather setup)*  
**n8n editor:** https://fridge-films-find-gloves.trycloudflare.com *(URL changes if cloudflared container is recreated — check `docker compose logs cloudflared` on VPS)*

Built with n8n, OpenRouter, Docker, and Cloudflare Tunnel on Hetzner VPS `178.104.254.165`.

*Rathmines Property Partners is a fictional agency for demonstration. Property data is fetched live from Daft.ie; email replies are drafts only.*
