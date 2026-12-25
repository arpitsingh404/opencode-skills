#!/usr/bin/env bash
set -euo pipefail
DST="$HOME/.config/opencode"; [ "${1:-}" = "--project" ] && DST="./.opencode"
for d in skills agents commands plugins tools; do rm -rf "$DST/$d"; done
rm -f "$DST/.telegram-profile-sync.json"
echo "Removed opencode-skills from $DST (your own opencode.json untouched)."
