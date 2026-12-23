#!/usr/bin/env bash
# Install FKSkills agents + skills.
#   ./install.sh --user            → ~/.claude (all projects)
#   ./install.sh <project-dir>     → <project-dir>/.claude (+ AGENTS.md if absent)
# An existing agent or skill with the same name is moved to .claude/fk-backup/<timestamp>/{agents,skills}/:
# Claude Code loads every folder under skills/ that has a SKILL.md, so a backup must not stay there.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d%H%M%S)"

if [ "${1:-}" = "--user" ]; then
  DEST="$HOME/.claude"; PROJECT=""
elif [ -n "${1:-}" ] && [ -d "$1" ]; then
  PROJECT="$(cd "$1" && pwd)"; DEST="$PROJECT/.claude"
else
  echo "usage: $0 --user | <project-dir>" >&2; exit 2
fi

BACKUP="$DEST/fk-backup/$STAMP"

copy() { # src agents|skills
  local name; name="$(basename "$1")"
  if [ -e "$DEST/$2/$name" ]; then
    mkdir -p "$BACKUP/$2"; mv "$DEST/$2/$name" "$BACKUP/$2/$name"; echo "backup: $BACKUP/$2/$name"
  fi
  mkdir -p "$DEST/$2"; cp -R "$1" "$DEST/$2/$name"
}

for f in "$SRC"/.claude/agents/*.md; do copy "$f" agents; done
for d in "$SRC"/.claude/skills/fk-*; do copy "$d" skills; done

if [ -n "$PROJECT" ] && [ ! -e "$PROJECT/AGENTS.md" ] && [ ! -e "$PROJECT/AGENTS.MD" ]; then
  cp "$SRC/AGENTS.md" "$PROJECT/AGENTS.md"; echo "added: $PROJECT/AGENTS.md"
fi

if [ -n "$PROJECT" ]; then
  python3 "$DEST/skills/fk-workspace/scripts/spec_scope.py" --install "$PROJECT"
fi

echo "Installed to $DEST:"
for f in "$SRC"/.claude/agents/*.md; do echo "  agent  $(basename "$f" .md)"; done
for d in "$SRC"/.claude/skills/fk-*; do echo "  skill  $(basename "$d")"; done
echo "Next: restart Claude Code (or /agents), then in the project: ask 'init specs' or run"
echo "  bash $DEST/skills/fk-workspace/scripts/init.sh <project-dir>"
