#!/usr/bin/env python3
"""Sync the fk agents and fk-* skills into a project and keep a hash manifest.

usage: sync_kit.py PROJECT_DIR [--check]

Copies .claude/agents/*.md and .claude/skills/fk-* from this checkout into
PROJECT_DIR/.claude, deletes kit files that were removed or renamed upstream
(only those listed in the previous manifest), and writes
PROJECT_DIR/.claude/fk-kit.manifest.json with the source commit and a sha256 per file.
It also adds the spec-scope hook to PROJECT_DIR/.claude/settings.json.
--check changes nothing: it exits 1 when the project differs from this checkout.
Stdlib only.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / ".claude"
MANIFEST = "fk-kit.manifest.json"


def kit_files(claude: Path) -> dict[str, str]:
    paths = list((claude / "agents").glob("*.md"))
    for skill in (claude / "skills").glob("fk-*"):
        paths += [p for p in skill.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    return {str(p.relative_to(claude)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def source_commit() -> str:
    run = subprocess.run(
        ["git", "-C", str(SRC.parent), "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    )
    return run.stdout.strip() or "unknown"


def sync(dest: Path) -> int:
    source = kit_files(SRC)
    manifest_path = dest / MANIFEST
    old = json.loads(manifest_path.read_text())["files"] if manifest_path.exists() else {}
    for rel in sorted(set(old) - set(source)):
        (dest / rel).unlink(missing_ok=True)
        for folder in (dest / rel).parents:
            if folder in (dest / "skills", dest / "agents") or not folder.is_dir() or any(folder.iterdir()):
                break
            folder.rmdir()
        print(f"removed {rel}")
    for rel in source:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SRC / rel, target)
    manifest_path.write_text(json.dumps({"source": source_commit(), "files": source}, indent=1) + "\n")
    hook = SRC / "skills" / "fk-workspace" / "scripts" / "spec_scope.py"
    subprocess.run([sys.executable, str(hook), "--install", str(dest.parent)], check=True)
    print(f"synced {len(source)} files from {source_commit()[:7]}")
    return 0


def check(dest: Path) -> int:
    source, local = kit_files(SRC), kit_files(dest)
    problems = [f"missing {r}" for r in sorted(set(source) - set(local))]
    problems += [f"extra {r}" for r in sorted(set(local) - set(source))]
    problems += [f"changed {r}" for r in sorted(set(source) & set(local)) if source[r] != local[r]]
    print("\n".join(problems) or f"kit matches ({len(source)} files)")
    return 1 if problems else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    dest = Path(args.project).resolve() / ".claude"
    return check(dest) if args.check else sync(dest)


if __name__ == "__main__":
    sys.exit(main())
