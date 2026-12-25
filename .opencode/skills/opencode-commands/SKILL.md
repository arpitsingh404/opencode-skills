---
name: opencode-commands
description: Custom slash commands for repetitive workflows.
---

# Opencode Commands

Custom slash commands for repetitive workflows.

## Rules
Commands live in `.opencode/commands/<name>.md`; filename becomes `/name`. Use `$ARGUMENTS`, `$1`, shell output injection and `@file` references sparingly (they cost tokens).
- One command = one repeatable workflow with a fixed output shape.
- Pin agent/model in frontmatter when the task is cheap or read-only.
- Keep command prompts short; move detail into a skill loaded on demand.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
