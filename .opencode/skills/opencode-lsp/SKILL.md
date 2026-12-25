---
name: opencode-lsp
description: LSP code intelligence instead of grep-and-guess.
---

# Opencode Lsp

LSP code intelligence instead of grep-and-guess.

## Rules
Enable via `lsp` in `opencode.json` (true for built-ins, or per-server command/extensions/env/disabled).
- Use diagnostics after edits instead of re-reading files.
- Go-to-definition/references beat full-tree grep for refactors.
- Disable servers for languages the project does not use.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
