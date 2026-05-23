#!/usr/bin/env bash
# Publish to https://github.com/sadqma/Detection-Spam-Messages
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v gh &>/dev/null; then
  echo "Install GitHub CLI: brew install gh"
  exit 1
fi

if ! gh auth status &>/dev/null; then
  echo "Log in to GitHub first:"
  gh auth login
fi

# Create repo if missing, then push
if ! gh repo view sadqma/Detection-Spam-Messages &>/dev/null; then
  gh repo create Detection-Spam-Messages \
    --public \
    --description "Detection Spam Messages — Kafka, ML, and web demo" \
    --source=. \
    --remote=origin \
    --push
else
  git push -u origin main
fi

echo "Done: https://github.com/sadqma/Detection-Spam-Messages"
