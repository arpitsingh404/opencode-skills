# Telegram channel
1. Create a bot with @BotFather, copy the token.
2. Get your numeric user ID (e.g. via @userinfobot).
3. `cp .env.example .env`, fill token + allowed IDs. Never commit `.env`.
4. Start OpenCode server locally: `opencode serve` (keep it on localhost).
5. Run: `set -a; . ./.env; python3 bot.py`
The bot ignores everyone not in TELEGRAM_ALLOWED_IDS. /run is a queue stub:
wire it to your `opencode serve` session endpoints for your OpenCode version,
or use the telegram-notify plugin for one-way "task done" alerts.
