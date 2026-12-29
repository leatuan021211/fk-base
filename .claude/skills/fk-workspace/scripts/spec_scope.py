#!/usr/bin/env python3
"""PreToolUse hook: let the spec-only agents write only under a project's specs/.

usage: spec_scope.py                  run as a hook: reads the hook JSON on stdin
       spec_scope.py --install DIR    add the kit's hooks (this one and fk-git-flow's branch_guard.py)
                                     to DIR/.claude/settings.json (idempotent)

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
# script under skills/ -> the tools it guards
KIT_HOOKS = {
    "fk-workspace/scripts/spec_scope.py": "Write|Edit|NotebookEdit",
    "fk-git-flow/scripts/branch_guard.py": "Bash|Write|Edit|NotebookEdit",
}


def hook_entries(skills: str) -> list[dict]:
    """PreToolUse entries for the kit's hooks, with the skills folder at `skills`."""
    entries = []
    for script, matcher in KIT_HOOKS.items():
        path = f"{skills}/{script}"
        # Python exits 2 (= block) when the script is missing, so test for the file first.
        command = f'if [ -f "{path}" ]; then python3 "{path}"; fi'
        entries.append({"matcher": matcher, "hooks": [{"type": "command", "command": command}]})
    return entries


def in_specs(target: Path, cwd: Path) -> bool:
    """True when target is under specs/ of the repository that contains it (or of cwd)."""
    root = next((p for p in target.parents if (p / ".git").exists()), cwd)
    return target.is_relative_to(root / ALLOWED_DIR)


def run_hook() -> int:
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    agent = str(data.get("agent_type") or "").rpartition(":")[2]  # a plugin agent is "plugin:name"
    if agent not in SPEC_ONLY_AGENTS or not raw:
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
    present = json.dumps(entries)
    missing = [
        entry
        for script, entry in zip(KIT_HOOKS, hook_entries("$CLAUDE_PROJECT_DIR/.claude/skills"), strict=True)
        if script.rsplit("/", 1)[1] not in present
    ]
    if not missing:
        return 0
    entries.extend(missing)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"added {len(missing)} hooks to {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", type=Path, metavar="DIR")
    args = parser.parse_args()
    return install(args.install) if args.install else run_hook()


if __name__ == "__main__":
    sys.exit(main())
