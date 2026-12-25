---
name: observability-logging
description: Audit logs, stats and health reporting for agents and bots.
---

# Observability Logging

Audit logs, stats and health reporting for agents and bots.

## Rules
- Audit who did what: timestamp, name (@username, id), chat, action — append-only JSON lines.
- Track tasks done/errors, commands, average duration; expose via /stats and /connection.
- Health = dependency checks with names and modes, not a bare 'ok'.
- Never log tokens, passwords, or full message bodies by default.
- Result first in reports: status, evidence, next step.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
