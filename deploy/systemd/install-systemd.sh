#!/usr/bin/env bash
# Install headless autostart: opencode serve + Telegram bot as systemd
# user services. After this, the bot works with the web dashboard closed,
# after reboot, and after logout (with linger). No browser needed.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
BIN="$(command -v opencode || echo "$HOME/.opencode/bin/opencode")"
DEST="$HOME/.config/systemd/user"
mkdir -p "$DEST"
for unit in opencode-serve.service opencode-telegram.service; do
  sed -e "s|__REPO__|$REPO|g" -e "s|__OPENCODE_BIN__|$BIN|g" \
    "$REPO/deploy/systemd/$unit" > "$DEST/$unit"
done
systemctl --user daemon-reload
systemctl --user enable --now opencode-serve.service opencode-telegram.service
# Keep services running after logout / start at boot without login:
loginctl enable-linger "$USER" 2>/dev/null || \
  echo "Note: run 'sudo loginctl enable-linger $USER' for boot autostart."
echo "Done. Bot is headless now — dashboard band karo, bot chalega."
echo "Status: systemctl --user status opencode-serve opencode-telegram"
echo "Logs:   journalctl --user -u opencode-telegram -f"
