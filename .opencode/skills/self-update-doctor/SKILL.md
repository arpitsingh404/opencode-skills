---
name: self-update-doctor
description: Keep this pack healthy and updated — doctor checks, safe update, rollback.
---

# Self Update Doctor

## Doctor first
Run `python3 scripts/doctor.py` — checks skill count/frontmatter, JSON validity, commands/agents/plugins present, bot profile/commands sync, secret scan, install freshness.

## Update safely
1. `./update.sh` (git pull --ff-only + reinstall + doctor). 2. If pull conflicts, stop and show diff — never force-overwrite user edits. 3. Re-run tests. 4. Telegram profile auto-syncs on install if token present.

## Rollback
`git log --oneline` -> checkout previous good commit -> `./install.sh` -> doctor. Keep zip backup of last working version.

## Rules
- Never update during user's live task without telling.
- Report version/counts before and after; evidence, not 'done' vibes.
