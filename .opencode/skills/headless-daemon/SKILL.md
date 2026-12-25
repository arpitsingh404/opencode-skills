---
name: headless-daemon
description: Run OpenCode + Telegram bot headless so the bot works with the web dashboard/browser closed — daemon supervisor, systemd, pm2, docker autostart. Use when the bot stops when the dashboard closes, or for boot autostart / crash restart.
---

# Headless Daemon (dashboard band, bot chalu)

## Root cause
The web dashboard is only a client. The bot needs two background
processes: `opencode serve` (headless API on 127.0.0.1:4096) and
`channels/telegram/bot.py` (Telegram polling). If serve was started
from/with the dashboard session, closing it kills serve and the bot
replies "server down". Fix: run both as supervised daemons.

## Built-in self-heal (default)
- `OPENCODE_MODE=auto` (default): serve HTTP API, `opencode run` CLI fallback.
- `OPENCODE_AUTOSTART=1` (default): if serve is down, bot.py spawns
  headless `opencode serve --hostname 127.0.0.1 --port 4096` detached
  (`start_new_session`, log `~/.local/state/opencode-serve.log`) and
  waits for `/global/health`. Localhost URLs only — never autostarts a
  public server.
- bot.py auto-loads `channels/telegram/.env`, so supervisors need no
  shell sourcing.

## Options (pick one)
1. **Daemon supervisor** (simplest, any OS):
   `python3 channels/telegram/daemon.py` — starts serve (adopts an
   already-running one), starts bot, restarts either with backoff,
   clean SIGTERM. `--no-serve` for bot-only.
2. **systemd** (Linux, boot autostart):
   `bash deploy/systemd/install-systemd.sh` — user units
   `opencode-serve` + `opencode-telegram`, `Restart=always`,
   `loginctl enable-linger` for start-at-boot without login.
   Logs: `journalctl --user -u opencode-telegram -f`.
3. **pm2**: `pm2 start deploy/pm2/ecosystem.config.cjs && pm2 save && pm2 startup`.
4. **Docker**: `docker compose -f deploy/docker/docker-compose.yml up -d --build`
   — `restart: unless-stopped`, no ports published, `.env` via env_file,
   auth/config in named volumes.

## Rules
- Keep serve on 127.0.0.1; if exposed, set `OPENCODE_SERVER_PASSWORD`
  in both serve env and bot `.env`.
- One bot instance per token — two pollers = Telegram 409 conflicts.
  Stop the old dashboard-launched bot before enabling a daemon.
- Verify headless: close dashboard/browser, send `/status` and a task
  on Telegram; restart machine and check again for boot autostart.
- Secrets stay in `.env` (gitignored), never in unit/compose files.

## Anti-patterns
- Depending on a browser tab / dashboard terminal staying open
- `nohup ... &` with no supervisor (dies silently, no restart, no logs)
- Publishing serve port publicly just to keep the bot alive
