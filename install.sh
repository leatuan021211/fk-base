#!/usr/bin/env bash
# Install FKSkills agents + skills.
#   ./install.sh --user            → ~/.claude (all projects)
#   ./install.sh <project-dir>     → <project-dir>/.claude (+ AGENTS.md if absent)
# Existing files with the same name are backed up as *.bak-<timestamp>.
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

copy() { # src dest
  if [ -e "$2" ]; then mv "$2" "$2.bak-$STAMP"; echo "backup: $2.bak-$STAMP"; fi
  mkdir -p "$(dirname "$2")"; cp -R "$1" "$2"
}

for f in "$SRC"/.claude/agents/*.md; do copy "$f" "$DEST/agents/$(basename "$f")"; done
for d in "$SRC"/.claude/skills/fk-*; do copy "$d" "$DEST/skills/$(basename "$d")"; done

if [ -n "$PROJECT" ] && [ ! -e "$PROJECT/AGENTS.md" ] && [ ! -e "$PROJECT/AGENTS.MD" ]; then
  cp "$SRC/AGENTS.MD" "$PROJECT/AGENTS.md"; echo "added: $PROJECT/AGENTS.md"
fi

if [ -n "$PROJECT" ]; then
  python3 "$DEST/skills/fk-workspace/scripts/spec_scope.py" --install "$PROJECT"
fi

echo "Installed to $DEST:"
for f in "$DEST"/agents/*.md; do
  case "$(basename "$f")" in
    strategist.md|analyst.md|architect.md|ux-designer.md|planner.md|refactorer.md|backend-engineer.md|frontend-engineer.md|qa-engineer.md|security-auditor.md|verifier.md)
      echo "  agent  $(basename "$f")" ;;
  esac
done
for d in "$DEST"/skills/fk-*; do [ -d "$d" ] && echo "  skill  $(basename "$d")"; done
echo "Next: restart Claude Code (or /agents), then in the project: ask 'init specs' or run"
echo "  bash $DEST/skills/fk-workspace/scripts/init.sh <project-dir>"
