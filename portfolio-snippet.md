### Smart Property Support (n8n demo)

Self-hosted workflow automation showcasing:

- **Multi-channel intake** — Gmail + Telegram
- **Sentiment triage** — angry customers escalated with AI summary + suggested solutions
- **AI property search** — natural-language location/price questions answered by LLM
- **Human-in-the-loop** — email drafts, not auto-send

**Email demo:** karlnolancompany@gmail.com (draft reply in inbox)  
**Telegram demo:** @YOUR_BOT_USERNAME *(set after BotFather setup)*  
**n8n editor:** https://fridge-films-find-gloves.trycloudflare.com *(URL changes if cloudflared container is recreated — check `docker compose logs cloudflared` on VPS)*

Built with n8n, OpenRouter, Docker, and Cloudflare Tunnel on Hetzner VPS `178.104.254.165`.

*Rathmines Property Partners is a fictional agency for demonstration. Property answers are AI-generated, not live portal listings; email replies are drafts only.*
