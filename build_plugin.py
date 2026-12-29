#!/usr/bin/env python3
"""Build the kit as one plugin zip: skills, agents and the hooks.

usage: build_plugin.py --version X.Y.Z [--out dist/fk-kit.zip]

Everything comes from .claude/ in this checkout, so an uploaded plugin cannot drift from the repo.
Exits 1 when a path holds a character that a plugin zip may not. Stdlib only.
"""

import argparse
import json
import sys
import zipfile
from pathlib import Path

from sync_kit import SRC, kit_files

sys.path.insert(0, str(SRC / "skills" / "fk-workspace" / "scripts"))
from spec_scope import hook_entries  # noqa: E402

NAME = "fk-kit"
DESCRIPTION = "Spec-driven delivery: fk skills and agents from requirement to merge."
FORBIDDEN = set("[]")


def build(version: str, out: Path) -> int:
    files = list(kit_files(SRC))
    bad = [name for name in files if FORBIDDEN & set(name)]
    if bad:
        print("not allowed in a plugin zip: " + ", ".join(bad), file=sys.stderr)
        return 1
    manifest = {"name": NAME, "version": version, "description": DESCRIPTION}
    hooks = {"hooks": {"PreToolUse": hook_entries("${CLAUDE_PLUGIN_ROOT}/skills")}}
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")
        archive.writestr("hooks/hooks.json", json.dumps(hooks, indent=2) + "\n")
        for name in files:
            archive.write(SRC / name, name)
    print(f"{out}: {len(files)} files, version {version}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", required=True, metavar="X.Y.Z")
    parser.add_argument("--out", type=Path, default=Path("dist") / f"{NAME}.zip")
    args = parser.parse_args()
    return build(args.version, args.out)


if __name__ == "__main__":
    sys.exit(main())
