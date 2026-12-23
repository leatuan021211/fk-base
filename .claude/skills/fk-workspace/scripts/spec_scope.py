#!/usr/bin/env python3
"""PreToolUse hook: let the spec-only agents write only under a project's specs/.

usage: spec_scope.py                  run as a hook: reads the hook JSON on stdin
       spec_scope.py --install DIR    add the hook to DIR/.claude/settings.json (idempotent)

The hook lives in project settings, not in agent frontmatter: a session started outside the
repository (several repositories side by side) refuses to load agents that carry hooks.
It acts only when `agent_type` is a spec-only agent. Exit 0 allows the call, exit 2 blocks it.
Bash is not covered.
"""

import argparse
import json
import sys
from pathlib import Path

SPEC_ONLY_AGENTS = {"analyst", "architect", "planner", "ux-designer"}
ALLOWED_DIR = "specs"
BLOCK = 2
MATCHER = "Write|Edit|NotebookEdit"
SCRIPT = "$CLAUDE_PROJECT_DIR/.claude/skills/fk-workspace/scripts/spec_scope.py"
# Python exits 2 (= block) when the script is missing, so test for the file first.
COMMAND = f'if [ -f "{SCRIPT}" ]; then python3 "{SCRIPT}"; fi'


def in_specs(target: Path, cwd: Path) -> bool:
    """True when target is under specs/ of the repository that contains it (or of cwd)."""
    root = next((p for p in target.parents if (p / ".git").exists()), cwd)
    return target.is_relative_to(root / ALLOWED_DIR)


def run_hook() -> int:
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if data.get("agent_type") not in SPEC_ONLY_AGENTS or not raw:
        return 0
    cwd = Path(data.get("cwd") or ".").resolve()
    target = (cwd / raw).resolve()
    if in_specs(target, cwd):
        return 0
    print(f"Blocked: {data['agent_type']} may write only under {ALLOWED_DIR}/ (tried {target}).", file=sys.stderr)
    return BLOCK


def install(project: Path) -> int:
    path = project / ".claude" / "settings.json"
    settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    entries = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if "spec_scope.py" in json.dumps(entries):
        return 0
    entries.append({"matcher": MATCHER, "hooks": [{"type": "command", "command": COMMAND}]})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"added the spec-scope hook to {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", type=Path, metavar="DIR")
    args = parser.parse_args()
    return install(args.install) if args.install else run_hook()


if __name__ == "__main__":
    sys.exit(main())
