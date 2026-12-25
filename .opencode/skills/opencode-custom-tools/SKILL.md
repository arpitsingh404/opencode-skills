---
name: opencode-custom-tools
description: Write custom tools the model can call safely.
---

# Opencode Custom Tools

Write custom tools the model can call safely.

## Rules
Tools live in `.opencode/tools/*.ts` using the `tool()` helper with a zod schema.
- One tool, one verb, typed args, bounded output (cap lines/bytes).
- Validate paths; never let a tool argument become raw shell.
- Return summaries, not dumps; errors as short strings the model can act on.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
