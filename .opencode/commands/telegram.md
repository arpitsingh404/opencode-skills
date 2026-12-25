---
description: /telegram — Telegram channel status, profile, or send an update (allowlisted chat only)
---

Telegram channel task: $ARGUMENTS

Use the telegram-channel skill. Reference: `channels/telegram/README.md`
(53 commands, reactions 👀→👨‍💻→👍, bot name/about/description/photo from
code, polling/webhook/proxy connection options) and `docs/telegram.md`.

- No arguments: report connection health (bot name/@username, mode,
  OpenCode serve status) and how to start the bot.
- "profile …": update bot name/about/description/photo via
  `update_bot_profile(...)` or the chat commands.
- Otherwise: send the text as a short status update to the allowlisted
  Telegram chat only. Never include tokens or secrets.
