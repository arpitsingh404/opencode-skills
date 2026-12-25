#!/usr/bin/env bash
# Install into ~/.config/opencode (global) or ./.opencode (project, with --project)
#
# After installing, the Telegram bot profile (name, about, description,
# command menu, menu button, photo) is synced AUTOMATICALLY from
# channels/telegram/bot-profile.json + commands.json — so installing or
# updating this repo updates the bot on Telegram to match, no BotFather
# steps. Needs TELEGRAM_BOT_TOKEN (env or channels/telegram/.env);
# without it the sync is skipped with a clear message and install still
# succeeds. Idempotent: unchanged profile = no API calls.
#
# Flags: --project  --core (only ~10 core skills: trim always-on overhead)
#        --sync-telegram (default)  --no-sync  --dry-run  --force-sync
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SRC="$ROOT/.opencode"
DST="$HOME/.config/opencode"
SYNC=1; DRY_RUN=0; FORCE=0; CORE=0
for arg in "$@"; do
  case "$arg" in
    --project) DST="./.opencode" ;;
    --core) CORE=1 ;;
    --sync-telegram) SYNC=1 ;;
    --no-sync) SYNC=0 ;;
    --dry-run) DRY_RUN=1 ;;
    --force-sync) FORCE=1 ;;
    *) echo "unknown flag: $arg (use --project --core --sync-telegram --no-sync --dry-run --force-sync)" >&2; exit 2 ;;
  esac
done
mkdir -p "$DST"
# Trim always-on: skill lists cost tokens every turn. --core installs only
# the ~10 core skills; add more later by copying from .opencode/skills/.
CORE_SKILLS="token-economy token-waste-audit opencode-token-saving context-compression tool-routing debugging verification-first security-awareness prompt-injection-defense unsupported-file-handler"
if [ "$CORE" = "1" ]; then
  mkdir -p "$DST/skills"
  for sk in $CORE_SKILLS; do cp -R "$SRC/skills/$sk" "$DST/skills/"; done
  cp -R "$SRC/agents" "$SRC/commands" "$SRC/plugins" "$SRC/tools" "$DST/"
  echo "Core install: 10 skills (trim always-on overhead; full set: ./install.sh)"
else
  cp -R "$SRC/skills" "$SRC/agents" "$SRC/commands" "$SRC/plugins" "$SRC/tools" "$DST/"
fi
echo "Installed opencode-skills into $DST"
echo "Optional: copy opencode.json + AGENTS.md into your project and edit them."

if [ "$SYNC" = "1" ]; then
  SYNC_ARGS=(--state-file "$DST/.telegram-profile-sync.json")
  [ "$DRY_RUN" = "1" ] && SYNC_ARGS+=(--dry-run)
  [ "$FORCE" = "1" ] && SYNC_ARGS+=(--force)
  if command -v python3 >/dev/null 2>&1; then
    # A sync failure must never fail the install itself.
    python3 "$ROOT/channels/telegram/sync_profile.py" "${SYNC_ARGS[@]}" \
      || echo "[telegram-sync] warning: profile sync failed (see above); install is complete, re-run sync_profile.py --force to retry."
  else
    echo "[telegram-sync] skipped: python3 not found."
  fi
fi
