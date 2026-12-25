---
name: opencode-hooks-plugins
description: Plugins and lifecycle hooks: guard, log, notify.
---

# Opencode Hooks Plugins

Plugins and lifecycle hooks: guard, log, notify.

## Rules
Plugins live in `.opencode/plugins/*.ts` and export an async function receiving context; return hook handlers (session, tool execute before/after, command, LSP diagnostics, compaction).
- Hooks must be fast, defensive (try/catch), and never block the agent on network calls.
- Use hooks for: secret guards, token budgets, auto-format, memory capture, Telegram notify on session idle.
- Test a plugin in isolation; a throwing hook must not kill the session.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
