---
name: file-transfer-automation
description: Safe file in/out automation: inbox, path guards, size limits, secret blocking.
---

# File Transfer Automation

Safe file in/out automation: inbox, path guards, size limits, secret blocking.

## Rules
- Resolve paths inside an allowed root; reject traversal (../) after abspath, not before.
- Block secret filenames (.env, *.pem, *.key, *token*) even for allowlisted users.
- Check size limits before upload; chunk or link instead of failing mid-transfer.
- Save incoming files with message-id names to avoid collisions and overwrites.
- Caption/instruction travels with the file path into the task prompt.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
