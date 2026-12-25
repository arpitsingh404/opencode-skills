---
name: release-automation
description: Ship checklists, versioning, changelogs and one-command releases.
---

# Release Automation

Ship checklists, versioning, changelogs and one-command releases.

## Rules
- Bump version in one place; registry/docs/counts regenerate from source, never hand-edited twice.
- Tests + linter green before push; push is one commit with a descriptive message.
- Verify after push by reading the remote file/commit back — 'pushed' needs evidence.
- Zip/release artefact rebuilt from the same tree that was pushed.
- Changelog entry: what changed, why, how to upgrade.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
