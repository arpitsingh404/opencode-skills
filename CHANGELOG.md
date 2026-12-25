# Changelog

## Unreleased
- Telegram bot profile photo: dedicated square bot image assets/telegram-bot-profile.webp auto-set on install/startup (README banner assets/opencode-skills-banner.webp stays separate)
- Telegram bot profile: email removed from description/profile; profile photo auto-set on install/startup from assets/opencode-skills-banner.webp (square JPG conversion, Pillow/ffmpeg/generated fallback)
- token-waste-audit skill (69 total): fresh session/compact rule, 8-10KB tool-output cap + read slices, reasoning-low + small_model + trim always-on; compaction auto/prune in opencode.json, token-guard cap 20KB->10KB head+tail, install.sh --core (10 skills), scripts/token-audit.py, /tokens + docs/token-saving.md rewritten
- 7 new skills (prompt-injection-defense, database-sql, docker-devops, ci-cd-automation, backup-recovery, self-update-doctor, frontend-ui) — 68 total
- /doctor /update /security commands (12 total)
- CI workflow, doctor.py health check, update.sh, uninstall.sh
- CONTRIBUTING, SECURITY, issue/PR templates, .editorconfig

## 3.0.0 — 2026-12-25
- Telegram bot v3: 53 commands, reactions, automatic profile sync on install
- unsupported-file-handler skill + extract-file.py (61 skills)
