#!/usr/bin/env python3
"""Create a FastAPI + Pydantic + PostgreSQL + Alembic project from the template.

usage: scaffold.py TARGET_DIR [--name PROJECT_NAME] [--force]

The project name (default: TARGET_DIR's name) replaces ``__project__`` in every text
file. Refuses a directory that already has a pyproject.toml unless --force is given.
Stdlib only.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"
TOKEN = "__project__"
NAME_RE = re.compile(r"^[a-z][a-z0-9-]*[a-z0-9]$")
TEXT_SUFFIXES = {".py", ".toml", ".ini", ".yml", ".yaml", ".md", ".mako", ".example", ".txt", ""}
SKIP = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".venv"}


def copy_tree(target: Path, name: str) -> list[Path]:
    written = []
    for source in sorted(TEMPLATE.rglob("*")):
        if any(part in SKIP for part in source.parts) or source.is_dir():
            continue
        relative = source.relative_to(TEMPLATE)
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix in TEXT_SUFFIXES or source.name.startswith("."):
            destination.write_text(source.read_text(encoding="utf-8").replace(TOKEN, name), encoding="utf-8")
        else:
            shutil.copy2(source, destination)
        written.append(relative)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target")
    parser.add_argument("--name", help="project name, lower-kebab-case")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    name = args.name or target.name.lower().replace("_", "-")
    if not NAME_RE.match(name):
        parser.error(f"project name {name!r} must be lower-kebab-case, e.g. order-service")
    if (target / "pyproject.toml").exists() and not args.force:
        parser.error(f"{target} already has a pyproject.toml; use --force to overwrite")
    target.mkdir(parents=True, exist_ok=True)
    files = copy_tree(target, name)
    print(f"created {len(files)} files in {target}")
    print("next:\n"
          f"  cd {target}\n"
          "  uv sync\n"
          "  cp .env.example .env && docker compose up -d db\n"
          "  python3 <fk-backend/feature>/scripts/new_feature.py <entity> --vi '<nhãn tiếng Việt>'\n"
          "  uv run alembic revision --autogenerate -m 'create <entities>'   # then review it\n"
          "  uv run pytest")
    return 0


if __name__ == "__main__":
    sys.exit(main())
