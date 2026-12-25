---
name: telegram-reactions
description: Message reactions as a progress UI: lifecycle states and user-reaction actions.
---

# Telegram Reactions

Message reactions as a progress UI: lifecycle states and user-reaction actions.

## Rules
- Lifecycle: 👀 seen → 🤔 queued → 👨‍💻 working → ✍ writing → 👍 done / 👎 error / 🫡 stopped.
- Only Telegram's fixed ReactionTypeEmoji set is legal — ✅/❌ are NOT in it; validate before setMessageReaction.
- One reaction per message for non-premium bots; a new call replaces, empty array clears.
- Read user reactions via message_reaction in allowed_updates (not sent by default); map 🫡=stop, 👍=approve, 👎=reject.
- Reactions are fire-and-forget: failure must never crash the main flow.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
