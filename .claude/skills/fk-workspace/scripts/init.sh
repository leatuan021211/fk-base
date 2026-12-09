#!/usr/bin/env bash
# Create specs/ in a project from the fk-workspace skeleton. Never overwrites.
# Usage: init.sh [project-root]   (default: current directory)
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT="${1:-.}"
DEST="$ROOT/specs"
TODAY="$(date +%Y-%m-%d)"

if [ -e "$DEST" ]; then
  echo "specs/ already exists at $DEST — nothing changed."
  exit 0
fi

mkdir -p "$DEST"
cp -R "$SKILL_DIR/skeleton/." "$DEST/"
# stamp today's date into skeleton files
find "$DEST" -name '*.md' -print0 | while IFS= read -r -d '' f; do
  sed -i.bak "s/{{DATE}}/$TODAY/g" "$f" && rm -f "$f.bak"
done

echo "Created $DEST"
find "$DEST" -type d | sed "s|^$ROOT/||" | sort
