---
name: opencode-mcp
description: Connect MCP servers without bloating context.
---

# Opencode Mcp

Connect MCP servers without bloating context.

## Rules
Configure servers under `mcp` in `opencode.json` (local command or remote URL, `enabled`, `environment`).
- Enable a server only for projects that need it; every tool schema costs tokens every turn.
- Prefer one focused server over five overlapping ones.
- Secrets go in env vars, never in the repo. Disable unused servers with `"enabled": false`.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
