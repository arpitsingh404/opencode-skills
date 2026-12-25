# Headless daemon — bot works with the web dashboard closed

**Problem:** bot tabhi kaam karta tha jab OpenCode dashboard/web khula ho.
**Cause:** dashboard sirf ek client hai; bot ko asal me `opencode serve`
(headless API, 127.0.0.1:4096) + `bot.py` (Telegram polling) chahiye.
Dashboard ke saath start hua serve dashboard band karte hi mar jata tha.

## Fix layers

1. **Bot self-heal (default, zero setup)** — `OPENCODE_MODE=auto` +
   `OPENCODE_AUTOSTART=1`: serve down ho to bot khud headless
   `opencode serve` spawn karke health ka wait karta hai; serve phir bhi
   na uthe to `opencode run` CLI fallback. Dashboard ki zaroorat hi nahi.
   bot.py `channels/telegram/.env` khud load karta hai.
2. **Daemon supervisor** — `python3 channels/telegram/daemon.py`
   serve + bot dono chalata hai, crash par backoff ke saath restart,
   pehle se chalta serve adopt karta hai (kill nahi karta).
3. **systemd** — `bash deploy/systemd/install-systemd.sh`
   boot autostart + logout ke baad bhi chalu (linger), `Restart=always`.
4. **pm2** — `pm2 start deploy/pm2/ecosystem.config.cjs && pm2 save && pm2 startup`
5. **Docker** — `docker compose -f deploy/docker/docker-compose.yml up -d --build`
   `restart: unless-stopped`, koi port public nahi.

## Verify

Dashboard/browser band karo → Telegram par `/status` aur ek task bhejo.
Reboot ke baad bhi jawab aaye to boot autostart sahi hai.
Ek token par ek hi bot instance rakho (do poller = 409 conflict).
