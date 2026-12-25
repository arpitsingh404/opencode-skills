---
name: opencode-token-saving
description: OpenCode-specific token saving: config, compaction, models.
---

# Opencode Token Saving

OpenCode-specific token saving: config, compaction, models.

## Rules
- `small_model` for titles/summaries; main model only for hard turns.
- Trim MCP servers and skills to what the project uses; schemas and skill lists cost every turn.
- Compact early with a summary that keeps decisions; start fresh sessions per task.
- Cap bash output (head/tail), read slices, batch independent calls.
- Measure with `scripts/token-counter.py` before/after changes.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
