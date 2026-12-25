---
name: code-navigation
description: Navigate code grep-first; read slices, not trees.
---

# Code Navigation

Navigate code grep-first; read slices, not trees.

## When to use
Bug hunt, feature work, code review, onboarding.

## Rules
- `rg symbol` before opening files; follow definitions, not folders.
- Read function + callers, not whole module.
- Check tests for expected behavior — cheapest spec.
- Note file:line for every finding.

## Workflow
1. Search symbol/error string.
2. Read definition slice + nearest test.
3. Trace one call path end-to-end; stop.

## Anti-patterns
- Opening every file in a directory
- Reading generated/vendored code
- Editing without finding callers

## Example
`rg "createUser" -n` → 3 hits → read 40 lines → fix.
