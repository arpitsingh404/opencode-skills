---
name: opencode-serve-api
description: Drive OpenCode over its HTTP API: sessions, messages, commands, abort.
---

# Opencode Serve Api

Drive OpenCode over its HTTP API: sessions, messages, commands, abort.

## Rules
- opencode serve on 127.0.0.1:4096; GET /global/health before assuming it is up.
- POST /session to create, POST /session/:id/message (sync) or /prompt_async, /command for slash commands, /abort to stop.
- Extract text parts from the response; surface info.error instead of empty replies.
- Basic auth via OPENCODE_SERVER_PASSWORD when the server is not purely local.
- Fallback: OPENCODE_MODE=auto — serve first, `opencode run` CLI when down.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
