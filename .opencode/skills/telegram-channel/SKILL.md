---
name: telegram-channel
description: Control and monitor OpenCode from Telegram safely.
---

# Telegram Channel

Control and monitor OpenCode from Telegram safely.

## Rules
Run the bridge in `channels/telegram/` with your own bot token from @BotFather.
- Allowlist your numeric Telegram user ID; ignore everyone else. Never commit the token.
- Commands: /status, /run <task>, /stop. Long output is truncated with a file/link reference.
- The bridge talks to a local `opencode serve` instance; keep it bound to localhost or behind auth. A public bot with shell access is remote code execution for strangers if the allowlist is wrong.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
