#!/usr/bin/env bash
# ── Install NextAura security hooks into a repo ──────────────────────────────
# Usage: bash install-hooks.sh /path/to/repo
set -euo pipefail

REPO="${1:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing NextAura security hooks into: $REPO"

# Ensure .git exists
if [ ! -d "$REPO/.git" ]; then
    echo "Error: $REPO is not a git repository."
    exit 1
fi

# Copy pre-commit hook
mkdir -p "$REPO/.git/hooks"
cp "$SCRIPT_DIR/pre-commit-leak-scan.sh" "$REPO/.git/hooks/pre-commit"
chmod +x "$REPO/.git/hooks/pre-commit"

# Copy .gitignore if not present
if [ ! -f "$REPO/.gitignore" ]; then
    cp "$SCRIPT_DIR/.gitignore.template" "$REPO/.gitignore"
    echo "  .gitignore installed"
else
    echo "  .gitignore already exists — verify it includes credential patterns"
fi

# Copy .env.template if not present
if [ ! -f "$REPO/.env.template" ]; then
    cp "$SCRIPT_DIR/.env.template" "$REPO/.env.template"
    echo "  .env.template installed"
fi

echo "✓ Security hooks installed. Pre-commit leak scanner is active."
