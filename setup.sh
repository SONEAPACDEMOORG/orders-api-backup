#!/usr/bin/env bash
# Usage: ./setup.sh https://github.com/<owner>/<new-empty-repo>.git
# Creates a local folder next to the kit named after the repo, pushes main,
# then asks whether to push the seeded PR branch as well.
#   Live repo   -> answer n (you create the branch and PR live in the session)
#   Backup repo -> answer y
set -euo pipefail
REMOTE="${1:?Usage: ./setup.sh https://github.com/<owner>/<new-empty-repo>.git}"
KIT="$(cd "$(dirname "$0")" && pwd)"
NAME="$(basename "$REMOTE" .git)"
WORK="$KIT/../$NAME"
rm -rf "$WORK"; mkdir -p "$WORK"
cp -R "$KIT/baseline/." "$WORK/"
cd "$WORK"
git init -b main
git add . && git commit -m "Orders API baseline"
git remote add origin "$REMOTE"
git push -u origin main
echo
echo "main is pushed to $REMOTE"
echo "Now, in the repo Settings: Advanced Security (Dependency graph, Dependabot alerts,"
echo "Dependabot security updates, Secret Protection, Push protection, CodeQL default setup)"
echo "and Rules > Rulesets (require a pull request with 1 approval on main)."
read -r -p "Push the seeded PR branch too? (y = backup repo, n = live repo) [n]: " ANSWER
if [ "${ANSWER:-n}" = "y" ]; then
  git checkout -b feature/order-search-export
  cp -R "$KIT/pr-changes/." "$WORK/"
  git add . && git commit -m "Add order search, invoice, export and bulk import"
  git push -u origin feature/order-search-export
  echo "Done. Open a pull request from feature/order-search-export into main."
else
  echo "Done. Local folder for the live demo: $WORK"
fi
