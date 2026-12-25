---
name: telegram-bot-advanced
description: Advanced Telegram bots: commands, inline mode, callbacks, files, topics.
---

# Telegram Bot Advanced

Advanced Telegram bots: commands, inline mode, callbacks, files, topics.

## Rules
- Single command registry drives /help, setMyCommands menu (per language/scope), and dispatch — never three lists.
- Inline keyboards + callback_query for one-tap actions; answerCallbackQuery always, edit instead of spamming new messages.
- Inline mode (@bot query) for shortcuts anywhere; personal results, short cache_time.
- Media in: download via getFile to an inbox, run caption as task with the saved path. Media out: sendDocument multipart, respect 50MB cloud limit.
- Forum topics: carry message_thread_id on every reply. Groups: ignore commands addressed to other bots.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
