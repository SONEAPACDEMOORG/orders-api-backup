#!/usr/bin/env bash
# Run from inside the live repo folder, on the feature branch:
#   git checkout -b feature/order-search-export
#   ../Session05-Demo-Kit/stage-pr-changes.sh
# Copies the seeded feature code into the working tree as uncommitted changes.
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
cp -R "$KIT/pr-changes/." "$PWD/"
git status --short
