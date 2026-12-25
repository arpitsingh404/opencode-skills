# Telegram channel — architecture

`channels/telegram/bot.py` is a single-file, stdlib-only bridge between
Telegram and a local OpenCode instance. No pip installs.

## Flow

```
Telegram user ──message/command/reaction──▶ bot.py ──HTTP──▶ opencode serve
     ▲                                        │  POST /session/:id/message
     └──── reply + reaction 👀→👨‍💻→👍 ────────┘  POST /session/:id/command
                                                  POST /session/:id/abort
                              fallback: `opencode run` subprocess (OPENCODE_MODE=cli/auto)
```

- One thread per update, one lock per chat: tasks queue per chat,
  `/stop` always gets through.
- Per-chat state: session id, agent, model, notify flag
  (persist with `TELEGRAM_STATE_FILE`).
- Typing indicator while a task runs; replies chunked to Telegram's
  4096-char limit, HTML-escaped.

## Command registry

`COMMANDS` in `bot.py` is the single source of truth: name, English +
Hinglish descriptions, usage, category. It generates `/help`,
`setMyCommands` (default + private-chat scope, en/hi), and
`commands.json` / `botfather-commands.txt`. 53 commands across General,
OpenCode, Sessions, Agents & models, Skills & commands, Reactions,
Settings, Profile, Connection. Plain text (non-command) runs as a task;
`/oc <cmd>` and `/review` etc. pass through to OpenCode slash commands.

## Names & profile

On startup (unless `TELEGRAM_SET_PROFILE=0`) the bot calls `getMe`,
`setMyName`, `setMyShortDescription`, `setMyDescription`,
`setMyCommands`, `setChatMenuButton`, and `setMyProfilePhoto` with the
dedicated square bot image (`assets/telegram-bot-profile.webp` in `bot-profile.json`,
auto-converted to JPG; the README banner is separate; `TELEGRAM_BOT_PHOTO` overrides). The same fields are editable
live from chat: `/setname`, `/setabout`, `/setdescription`, `/setphoto`
(reply to a photo; the bot downloads it via `getFile` and re-uploads),
`/delphoto`. `make_profile_image.py` generates a 512×512 PNG with only
zlib/struct. Logs and `/whoami` always show `Name (@username, id …)`.

## Reactions

Bot → user message, via `setMessageReaction`:
👀 seen, 🤔 queued, 👨‍💻 working, ✍ writing, 👍 done, 👎 error,
🫡 stopped, 🙈 denied. Only Telegram's fixed ReactionTypeEmoji set is
legal (✅/❌ are not in it); the bot validates before calling.
User → bot message: `message_reaction` / `message_reaction_count` are
requested in `allowed_updates` (they are not sent by default);
🫡 aborts, and with `TELEGRAM_REACTION_REPLIES=1` 👍/👎/🤔/👀 get replies.
Manual: reply with `/react <emoji>` or `/react off`.

## Connection options

| Layer | Options |
|---|---|
| Updates | Long polling (default) or webhook (`TELEGRAM_MODE=webhook`, secret-token header verified, `GET /` health check, `drop_pending_updates`) |
| Telegram API | `TELEGRAM_API_BASE` for a local Bot API server, `TELEGRAM_PROXY` for http(s) proxy, `TELEGRAM_RETRIES` exponential backoff honouring 429 `retry_after` |
| OpenCode | `OPENCODE_MODE=serve` (HTTP API, optional basic auth via `OPENCODE_SERVER_PASSWORD`), `cli` (`opencode run --agent/--model`), `auto` (serve, CLI fallback when down) |
| Broadcast | `/announce` to all `TELEGRAM_ALLOWED_CHAT_IDS`; `/connection` health report |

## Security model

Numeric-ID allowlist is mandatory (bot exits without it), optional
chat-ID pinning, group commands addressed to other bots are ignored,
`/shell` off by default, webhook secret required in practice, token
only in `.env`. Treat the bot as a remote shell for allowlisted users —
because that is what it is.

## Automatic profile sync on install

`channels/telegram/bot-profile.json` (name/about/description/menu/photo — photo auto-set from `assets/telegram-bot-profile.webp`, no email in the profile) + `commands.json` (53 commands, en+hi) are synced to Telegram automatically at the end of every `./install.sh` via `channels/telegram/sync_profile.py`. No token = skip (install still succeeds); unchanged hash = no API calls. `--no-sync` / `--dry-run` / `--force-sync` flags; env overrides win over the file.
