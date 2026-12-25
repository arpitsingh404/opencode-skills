---
name: opencode-memory
description: Durable memory across sessions: AGENTS.md plus notes.
---

# Opencode Memory

Durable memory across sessions: AGENTS.md plus notes.

## Rules
OpenCode reads `AGENTS.md` (project) and `~/.config/opencode/AGENTS.md` (global) as standing instructions.
- Keep AGENTS.md small: build/test commands, conventions, gotchas. Link out, don't dump.
- Store durable facts in `memory/` notes; recall by grep, write only facts that will matter next month.
- On compaction, preserve decisions, file paths, and open blockers; drop raw logs.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
