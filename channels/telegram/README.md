# Telegram channel for OpenCode

Control your local OpenCode agent from Telegram: send a task, watch the
reaction change 👀 → 👨‍💻 → 👍, get the result in chat. Stdlib-only Python
(`bot.py`), no dependencies, long polling.

## Setup (5 minutes)

1. **Create the bot** — talk to [@BotFather](https://t.me/BotFather):
   `/newbot`, pick a display name (e.g. `OpenCode Assistant`) and a
   username ending in `bot` (e.g. `arpit_opencode_bot`). Copy the token.
2. **Get your numeric ID** — message [@userinfobot](https://t.me/userinfobot).
3. **Configure**:
   ```bash
   cd channels/telegram
   cp .env.example .env   # fill TELEGRAM_BOT_TOKEN + TELEGRAM_ALLOWED_IDS
   ```
4. **Run it headless** (web dashboard/browser band ho tab bhi bot chalega):
   ```bash
   python3 daemon.py   # supervises headless `opencode serve` + bot, auto-restart
   ```
   Or just `python3 bot.py` — with `OPENCODE_AUTOSTART=1` (default) the bot
   spawns headless serve itself when down, CLI fallback if that fails.
   Boot autostart: `bash ../../deploy/systemd/install-systemd.sh`,
   pm2: `pm2 start ../../deploy/pm2/ecosystem.config.cjs`,
   Docker: `docker compose -f ../../deploy/docker/docker-compose.yml up -d`.
   See [docs/headless-daemon.md](../../docs/headless-daemon.md).
6. Open your bot in Telegram and send `/start`.

**Automatic profile sync (install = update):** `bot-profile.json` in this
folder is the single source of truth for the bot's name, about text,
description, menu button and photo; `commands.json` holds the command
menu. Every `./install.sh` run ends by syncing both to Telegram
(`sync_profile.py`: `setMyName`, `setMyShortDescription`,
`setMyDescription`, `setMyCommands` en+hi, `setChatMenuButton`, and the
profile photo auto-set from `../../assets/telegram-bot-profile.webp` (dedicated square bot image; README banner separate)
(converted to a square JPG during sync) — so installing/updating this repo automatically changes the bot's
name/about/description/commands on Telegram to match the repo. Token is
read from `TELEGRAM_BOT_TOKEN` or `.env` here; without it the sync is
skipped and install still succeeds. Unchanged profile = no API calls
(hash state file). Manual: `python3 sync_profile.py [--dry-run] [--force]`;
disable with `./install.sh --no-sync`.

On startup the bot also sets the same profile from `bot-profile.json`
(env `TELEGRAM_BOT_NAME` etc. override the file) — the same things
BotFather's `/setname`, `/setabouttext`, `/setdescription`,
`/setcommands` do. Set `TELEGRAM_SET_PROFILE=0` to manage them in
BotFather instead. `botfather-commands.txt` has the paste-ready command
list, and `commands.json` is the machine-readable registry.

## Names

| Thing | Where it comes from |
|---|---|
| Bot display name | `TELEGRAM_BOT_NAME` (default `OpenCode Assistant`), or `/setname <name>` in chat |
| Bot username | chosen in BotFather, shown by `/botinfo` |
| Your name / username / ID | Telegram profile, shown by `/whoami` and in logs |
| Owner name | `TELEGRAM_OWNER_NAME` (optional, shown in `/botinfo`) |
| Agent names | `.opencode/agents/` — list with `/agents`, pick with `/agent planner` |
| Skill names | `.opencode/skills/` — list with `/skills` |
| Session names | `/new <title>`, list with `/sessions` |

## Commands (53)

Plain text also works — any message that is not a command runs as a task.

**General** — `/start` `/help` `/menu` `/ping` `/whoami` `/botinfo`
`/setname <name>` `/version`

**OpenCode** — `/status` `/run <task>` `/ask <question>` `/stop`

**Sessions** — `/new [title]` `/sessions` `/session <id>` `/history`
(each chat keeps its own session; set `TELEGRAM_STATE_FILE` to persist
across restarts)

**Agents & models** — `/agents` `/agent <name>` `/models`
`/model <provider/model>`

**Skills & OpenCode slash commands** — `/skills` `/oc <command> [args]`
plus direct passthrough: `/review` `/test` `/commit` `/explain` `/fix`
`/ship` `/memory` `/tokens`

**Reactions** — `/react <emoji>` (reply to a message), `/reactions`

**Settings** — `/notify` `/quiet` `/settings`

**Profile** — `/about` `/setabout <text>` `/setdescription <text>`
`/setphoto` (reply to a photo) `/delphoto` — update the bot's name
(`/setname`), about text, description and profile image from chat,
no BotFather needed.

**Connection** — `/connection` `/reconnect` `/announce <text>`

**Files** — `/file <path>` (send a workspace file back, secrets blocked),
`/export` (session as a markdown file). Send the bot a photo/document/
voice note: it downloads to `TELEGRAM_INBOX_DIR`; with a caption it runs
as a task on that file.

**Tasks** — `/tasks` `/stats` `/remind 10m <text>` `/reminders`,
plus `/pin` `/unpin` (reply) and `/search <query>` across skills,
agents and commands. While a task runs you get a live progress message
(elapsed seconds, edited in place) next to the 👨‍💻 reaction.
Inline mode: enable `/setinline` in BotFather, then `@YourBot <query>`
anywhere offers command shortcuts. Forum topics, rate limiting
(`TELEGRAM_RATE_LIMIT`/min) and an optional audit log
(`TELEGRAM_AUDIT_LOG`) are built in.

**Advanced** — `/shell <cmd>` (off unless `TELEGRAM_ALLOW_SHELL=1`)

`/menu` opens inline buttons (Status / New session / Sessions / Agents /
Skills / Stop / Help) so most things are one tap.

## Message reactions

The bot reacts to your message as the task progresses — no need to
stare at "typing…":

| Reaction | Meaning |
|---|---|
| 👀 | seen |
| 🤔 | queued (previous task still running) |
| 👨‍💻 | working |
| ✍ | writing the reply |
| 👍 | done |
| 👎 | error |
| 🫡 | stopped via `/stop` |
| 🙈 | denied / unknown command |

Your reactions on bot messages are also understood (the bot subscribes
to `message_reaction` updates): 🫡 stops the task; with
`TELEGRAM_REACTION_REPLIES=1`, 👍 approve, 👎 reject, 🤔 explain and
👀 status get a reply. `/react <emoji>` (as a reply) sets any allowed
reaction manually, `/react off` clears it.

Note: Telegram only allows a fixed emoji set for bot reactions —
✅/❌ are **not** in it, which is why done/error are 👍/👎.
`commands.json` lists the full allowed set. Disable with
`TELEGRAM_REACTIONS=0`.

## How it talks to OpenCode

`bot.py` uses the `opencode serve` HTTP API on localhost:
`GET /global/health`, `POST /session`, `GET /session`,
`POST /session/:id/message` (sync, waits for the reply),
`POST /session/:id/command` (slash commands), `POST /session/:id/abort`
(`/stop`). If you set `OPENCODE_SERVER_PASSWORD` on the server, put the
same value in `.env`. Long replies are chunked; a typing indicator runs
while a task executes; each chat queues its own tasks so `/stop` always
gets through.

## Security — read this

- **Allowlist is mandatory.** The bot refuses to start without
  `TELEGRAM_ALLOWED_IDS` and silently ignores everyone else. A bot
  wired to a coding agent is remote code execution if the allowlist is
  wrong. Optionally also pin `TELEGRAM_ALLOWED_CHAT_IDS`.
- Keep `opencode serve` on `127.0.0.1` or behind its password; never
  expose it publicly for the bot's sake.
- Never commit `.env`. If the token leaks, revoke it in BotFather
  (`/revoke`) immediately.
- `/shell` is off by default for a reason.

## Tests

```bash
python3 test_bot.py    # offline: registry, reactions, parsing, chunking
```

## Bot profile: name, about, description, image

Everything BotFather does, from code or chat:

| Profile field | Bot API | Env (startup) | Chat command |
|---|---|---|---|
| Name | `setMyName` | `TELEGRAM_BOT_NAME` | `/setname <name>` |
| About (short, ≤120) | `setMyShortDescription` | `TELEGRAM_BOT_SHORT_DESCRIPTION` | `/setabout <text>` |
| Description (≤512) | `setMyDescription` | `TELEGRAM_BOT_DESCRIPTION` | `/setdescription <text>` |
| Profile photo | `setMyProfilePhoto` | auto: `assets/telegram-bot-profile.webp` from `bot-profile.json`; override `TELEGRAM_BOT_PHOTO=/path/img.png` | `/setphoto` (reply to a photo), `/delphoto` |
| Command menu | `setMyCommands` | automatic (en + hi) | — |
| Menu button | `setChatMenuButton` | automatic | — |

The repo banner is used automatically — no BotFather /setuserpic step.
To use another image, set `TELEGRAM_BOT_PHOTO=/path/img.jpg` (or generate
one: `python3 make_profile_image.py bot-profile.png`). In code:
`update_bot_profile(name=..., short_description=..., description=...,
photo_path=...)` does all four in one call.

## Powerful connection options

| Option | Env | Notes |
|---|---|---|
| Long polling | `TELEGRAM_MODE=polling` (default) | No public URL; works behind NAT |
| Webhook | `TELEGRAM_MODE=webhook`, `TELEGRAM_WEBHOOK_URL=https://…`, `TELEGRAM_WEBHOOK_PORT`, `TELEGRAM_WEBHOOK_SECRET` | Instant updates; put Caddy/nginx/cloudflared in front; secret token verified per request; `GET /` health check |
| Proxy | `TELEGRAM_PROXY=http://user:pass@host:port` | For restricted networks |
| Local Bot API server | `TELEGRAM_API_BASE=http://127.0.0.1:8081` | Self-hosted Bot API: bigger uploads, no cloud limits |
| Retries/backoff | `TELEGRAM_RETRIES=3` | Exponential backoff; Telegram 429 `retry_after` honoured |
| OpenCode via HTTP | `OPENCODE_MODE=serve`, `OPENCODE_URL`, `OPENCODE_SERVER_PASSWORD` | Full sessions/agents/commands |
| OpenCode via CLI | `OPENCODE_MODE=cli`, `OPENCODE_BIN=opencode` | `opencode run` subprocess, no server needed |
| Auto fallback | `OPENCODE_MODE=auto` (default) | Serve first, CLI if the server is down |
| Broadcast | `/announce <text>` | Sends to all `TELEGRAM_ALLOWED_CHAT_IDS` |
| Health | `/connection`, `/reconnect` | Telegram + OpenCode status in one message |
