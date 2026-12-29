#!/usr/bin/env python3
"""Add a feature slice (model, schemas, errors, repository, service, dependencies, router,
unit tests, API tests) to a project created by fk-backend/scaffold, and register it.

usage: new_feature.py ENTITY [--plural PLURAL] [--en LABEL] [--vi LABEL] [--root DIR]

  ENTITY   singular snake_case name, e.g. product or order_item
  --plural plural snake_case (default ENTITY + "s")
  --en     English label used in messages (default ENTITY with spaces)
  --vi     Vietnamese label used in messages (required, e.g. "sản phẩm")

Then create the migration (`alembic revision --autogenerate`), review it, and adapt the
generated fields, rules and tests to the TS/DB docs. Stdlib only.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"
SNAKE_RE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
TEMPLATE_SUFFIX = ".tmpl"
ROUTER_FILE = Path("src/app/api/router.py")
MODELS_FILE = Path("src/app/db/models.py")
IMPORT_MARKER = "# [fk-py-feature] feature router imports"
ROUTER_MARKER = "# [fk-py-feature] feature routers"
MODELS_MARKER = "# [fk-py-feature] feature models"
TEST_PACKAGES = ("tests/unit/features", "tests/api/features")


def tokens(entity: str, plural: str, en: str, vi: str) -> dict[str, str]:
    camel = "".join(part.capitalize() for part in entity.split("_"))
    # Longest tokens first so that no token is a prefix of a later one.
    return {
        "__entities_kebab__": plural.replace("_", "-"),
        "__entities__": plural,
        "__Entities__": "".join(part.capitalize() for part in plural.split("_")),
        "__ENTITY__": entity.upper(),
        "__Entity__": camel,
        "__entity__": entity,
        "__Label_en__": en[:1].upper() + en[1:],
        "__label_en__": en,
        "__label_vi__": vi,
    }


def render(text: str, values: dict[str, str]) -> str:
    for token, value in values.items():
        text = text.replace(token, value)
    return text


def insert_after(path: Path, marker: str, line: str) -> None:
    text = path.read_text(encoding="utf-8")
    if marker not in text:
        sys.exit(f"marker '{marker}' not found in {path}; add it back or register the feature by hand")
    if line in text:
        return
    path.write_text(text.replace(marker, f"{marker}\n{line}", 1), encoding="utf-8")


def format_files(root: Path, files: list[Path]) -> None:
    """Re-wrap lines that grew past the limit after token replacement (best effort)."""
    uv = shutil.which("uv")
    if uv is None:
        print("uv not found: run `ruff check --fix` and `ruff format` on the new files yourself")
        return
    for command in (["ruff", "check", "--fix", "--quiet"], ["ruff", "format", "--quiet"]):
        subprocess.run([uv, "run", "--quiet", *command, *map(str, files)], cwd=root, check=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("entity")
    parser.add_argument("--plural")
    parser.add_argument("--en")
    parser.add_argument("--vi", required=True)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    entity, plural = args.entity, args.plural or f"{args.entity}s"
    for name in (entity, plural):
        if not SNAKE_RE.match(name):
            parser.error(f"{name!r} must be snake_case")
    root = Path(args.root).resolve()
    if not (root / ROUTER_FILE).exists():
        parser.error(f"{root} is not an fk-backend/scaffold project ({ROUTER_FILE} missing)")
    feature_dir = root / "src/app/features" / entity
    if feature_dir.exists():
        parser.error(f"{feature_dir} already exists")

    values = tokens(entity, plural, args.en or entity.replace("_", " "), args.vi)
    written = []
    for source in sorted(TEMPLATE.rglob(f"*{TEMPLATE_SUFFIX}")):
        relative = Path(render(str(source.relative_to(TEMPLATE)), values).removesuffix(TEMPLATE_SUFFIX))
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(render(source.read_text(encoding="utf-8"), values), encoding="utf-8")
        written.append(relative)
    for package in TEST_PACKAGES:
        init = root / package / "__init__.py"
        if not init.exists():
            init.write_text("", encoding="utf-8")

    camel = values["__Entity__"]
    insert_after(root / ROUTER_FILE, IMPORT_MARKER,
                 f"from app.features.{entity}.router import router as {entity}_router")
    insert_after(root / ROUTER_FILE, ROUTER_MARKER, f"v1_router.include_router({entity}_router)")
    insert_after(root / MODELS_FILE, MODELS_MARKER,
                 f"from app.features.{entity}.models import {camel}  # noqa: F401")

    format_files(root, [root / path for path in written])
    print("\n".join(f"  + {path}" for path in written))
    print(f"registered {entity} in {ROUTER_FILE} and {MODELS_FILE}")
    print("next:\n"
          f"  uv run alembic revision --autogenerate -m 'create {plural}'   # review: constraint names, downgrade\n"
          "  uv run ruff check --fix . && uv run ruff format . && uv run mypy\n"
          "  uv run pytest")
    return 0


if __name__ == "__main__":
    sys.exit(main())
