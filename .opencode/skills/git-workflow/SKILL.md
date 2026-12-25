---
name: git-workflow
description: Small commits, clear messages, branches that merge cleanly.
---

# Git Workflow

Small commits, clear messages, branches that merge cleanly.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- Commit = one logical change; message says why, not just what.
- Branch per task; rebase/merge main often, resolve small conflicts early.
- Never commit secrets, generated junk, or unrelated formatting.
- Review your own diff before pushing.
- Tag releases; changelog from commits, not memory.

## Workflow
1. Branch from latest main.
2. Commit in logical slices.
3. Self-review diff, run tests.
4. Push, PR with summary + test evidence.

## Anti-patterns
- 'fix stuff' commits
- Week-long branches with mega-merge

## Example
feat: add retry to upload — body explains failure mode + test.
