---
name: opencode-permissions
description: Permission rules that keep speed and safety.
---

# Opencode Permissions

Permission rules that keep speed and safety.

## Rules
Set `permission` in `opencode.json` per tool: allow / ask / deny, with bash command patterns.
- Allow read/grep/glob; ask on edit outside the project and on destructive bash (rm, git push, curl | sh).
- Read-only agents get edit: deny. Yolo mode is for throwaway sandboxes only.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
