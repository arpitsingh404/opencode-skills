---
name: refactoring
description: Change structure without changing behavior, in small verified steps.
---

# Refactoring

Change structure without changing behavior, in small verified steps.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- Tests green before, between, and after each step.
- One refactor per commit: rename, extract, move — not all three.
- Refactor toward the next change, not toward abstract purity.
- Delete dead code; version control remembers.
- If behavior must change, that's a feature — separate it.

## Workflow
1. Confirm test coverage of touched area.
2. Smallest structural change.
3. Run tests.
4. Repeat or stop when next change is easy.

## Anti-patterns
- Big-bang rewrites
- Refactoring untested code blind

## Example
Extract validation from handler; tests pass; now adding a rule is 3 lines.
