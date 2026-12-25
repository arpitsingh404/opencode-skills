#!/usr/bin/env bash
# Install into ~/.config/opencode (global) or ./.opencode (project, with --project)
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)/.opencode"
if [ "${1:-}" = "--project" ]; then DST="./.opencode"; else DST="$HOME/.config/opencode"; fi
mkdir -p "$DST"
cp -R "$SRC/skills" "$SRC/agents" "$SRC/commands" "$SRC/plugins" "$SRC/tools" "$DST/"
echo "Installed opencode-skills into $DST"
echo "Optional: copy opencode.json + AGENTS.md into your project and edit them."
