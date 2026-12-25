#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -n "$(git status --porcelain)" ]; then echo 'Local changes present — commit/stash first, not overwriting.'; git status --short; exit 1; fi
git pull --ff-only
./install.sh "$@"
python3 scripts/doctor.py
echo 'Updated + healthy.'
