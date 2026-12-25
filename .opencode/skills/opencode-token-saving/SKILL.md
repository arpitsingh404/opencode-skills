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

## Hard rules (from a real token-waste audit)
- Fresh session per big task; `/compact` to continue the same task.
  Cache read of a bloated context is usually the #1 cost (58% in audit).
- `"compaction": {"auto": true, "prune": true, "reserved": 10000}` in
  opencode.json; `small_model` always set for titles/summaries/compaction.
- Tool output cap 8-10KB (token-guard plugin); read slices, grep first,
  head/tail. Any output >30KB = re-run narrower.
- Reasoning low/none + concise output on simple tasks.
- Trim always-on: ~10 core skills per project (`install.sh --core`),
  rest on trigger; unused MCP/LSP off. Lists cost every turn.
- Audit with /tokens + `scripts/token-audit.py`; see token-waste-audit skill.
