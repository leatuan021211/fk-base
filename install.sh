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

# Skills merged into others in TASK-023: move an installed copy out of the way, or both would load.
RETIRED="fk-anti-slop fk-assets fk-change-request fk-changelog fk-codebase-design fk-codebase-map fk-db-design fk-design-direction fk-design-tokens fk-dod-eval fk-flow-design fk-improve-audit fk-module-design fk-next-api fk-next-scaffold fk-next-screen fk-next-security fk-next-ux fk-py-errors fk-py-feature fk-py-quality fk-py-scaffold fk-py-testing fk-sec-audit fk-sec-dast fk-sec-review fk-sec-scan fk-sec-threat-model fk-system-design fk-tech-spec fk-test-api fk-test-db fk-test-design fk-test-ui fk-wireframe"

for name in $RETIRED; do
  if [ -e "$DEST/skills/$name" ]; then
    mkdir -p "$BACKUP/skills"; mv "$DEST/skills/$name" "$BACKUP/skills/$name"; echo "retired: $BACKUP/skills/$name"
  fi
done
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
