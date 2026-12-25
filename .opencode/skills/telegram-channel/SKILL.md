---
name: telegram-channel
description: Control and monitor OpenCode from Telegram — commands, names, reactions, bot profile, connection options. Use when setting up or operating the Telegram bot bridge.
---

# Telegram Channel

Full bot bridge in `channels/telegram/` (stdlib Python, no deps).
Setup and command reference: `channels/telegram/README.md`,
`docs/telegram.md`, machine-readable registry: `channels/telegram/commands.json`.

## Rules
- Run with your own bot token from @BotFather (`TELEGRAM_BOT_TOKEN` in `.env`, never committed).
- Allowlist numeric Telegram IDs (`TELEGRAM_ALLOWED_IDS`); the bot refuses to start without it and ignores everyone else. A public bot with shell/agent access is remote code execution for strangers.
- Keep `opencode serve` on localhost or behind `OPENCODE_SERVER_PASSWORD`.
- `/shell` stays off unless `TELEGRAM_ALLOW_SHELL=1` is a deliberate choice.

## Commands (53)
Plain message = task. Registry in `bot.py:COMMANDS` drives /help,
`setMyCommands` menu (en + Hinglish), and dispatch — add commands there.
- General: /start /help /menu /ping /whoami /botinfo /setname /version
- OpenCode: /status /run /ask /stop
- Sessions: /new /sessions /session /history (per-chat session)
- Agents/models: /agents /agent /models /model
- Skills/commands: /skills /oc + passthrough /review /test /commit /explain /fix /ship /memory /tokens
- Reactions: /react (reply to a message) /reactions
- Settings: /notify /quiet /settings
- Profile: /about /setabout /setdescription /setphoto /delphoto
- Connection: /connection /reconnect /announce
- Files/tasks: /file /export /tasks /stats /remind /reminders /pin /unpin /search;
  incoming media downloads to the inbox and runs with its caption;
  inline mode (@Bot query), forum topics, rate limit, audit log, live
  progress message editing
Inline button menu via /menu (callback_query).

## Names & bot profile
Bot name/about/description/photo are set from code on startup
(`TELEGRAM_BOT_NAME`, `TELEGRAM_BOT_SHORT_DESCRIPTION`,
`TELEGRAM_BOT_DESCRIPTION`, `TELEGRAM_BOT_PHOTO`) via `setMyName`,
`setMyShortDescription`, `setMyDescription`, `setMyProfilePhoto` —
or live from chat (/setname, /setabout, /setdescription, /setphoto
replying to a photo). `update_bot_profile(...)` does all four.
Generate an image: `python3 channels/telegram/make_profile_image.py`.
User/agent/skill/session names are shown by /whoami, /agents, /skills,
/sessions — prefer names over bare IDs in replies and logs.

## Message reactions
Lifecycle on the user's message: 👀 seen → 🤔 queued → 👨‍💻 working →
✍ writing → 👍 done / 👎 error / 🫡 stopped. Telegram's allowed
reaction set has no ✅/❌ — never use them. User reactions are read via
`message_reaction` in allowed_updates (🫡 = stop; optional replies for
👍/👎/🤔/👀). One reaction per message for bots; a new call replaces it,
empty array clears it.

## Connection options
- `TELEGRAM_MODE=polling` (default, NAT-friendly) or `webhook`
  (public HTTPS URL + `TELEGRAM_WEBHOOK_SECRET`, reverse proxy in front).
- `TELEGRAM_PROXY`, `TELEGRAM_API_BASE` (local Bot API server),
  `TELEGRAM_RETRIES` with backoff + 429 retry_after handling.
- OpenCode: `OPENCODE_MODE=serve|cli|auto` — HTTP API
  (`POST /session/:id/message`, `/command`, `/abort`), `opencode run`
  CLI fallback, or auto. Check with /connection.

## Anti-patterns
- Open bot / allowlist by username instead of numeric ID
- Committing the token or `.env`; exposing `opencode serve` publicly
- Reacting with emoji outside Telegram's allowed set (fails silently)
- Enabling everything (shell, webhook without secret) by default
