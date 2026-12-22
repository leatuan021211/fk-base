#!/usr/bin/env python3
"""PreToolUse hook: let spec-only agents write only under <project>/specs/.

Reads the hook JSON on stdin. Exit 0 allows the call; exit 2 blocks it and
prints the reason to stderr. Wired into the analyst, architect, planner and
ux-designer agents (Write and Edit). Bash is not covered by this hook.
"""

import argparse
import json
import os
import sys
from pathlib import Path

ALLOWED_DIR = "specs"
BLOCK = 2


def main() -> int:
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args()
    data = json.load(sys.stdin)
    raw = (data.get("tool_input") or {}).get("file_path")
    if not raw:
        return 0
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()).resolve()
    target = Path(raw)
    target = (target if target.is_absolute() else root / target).resolve()
    if target.is_relative_to(root / ALLOWED_DIR):
        return 0
    print(f"Blocked: this agent may write only under {ALLOWED_DIR}/ (tried {target}).", file=sys.stderr)
    return BLOCK


if __name__ == "__main__":
    sys.exit(main())
