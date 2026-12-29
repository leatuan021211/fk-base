#!/usr/bin/env python3
"""Create a Next.js frontend (App Router, TypeScript strict, next-intl EN/VI, typed backend
client, BFF session, nonce CSP, Vitest + Playwright) from the fk-frontend/scaffold template.

usage: scaffold.py TARGET [--name kebab-name] [--app-name "Display Name"] [--force]

Then: cd TARGET && npm install && cp .env.example .env.local && npm run api:types && npm run check
Stdlib only.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"
KEBAB_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
TEXT_SUFFIXES = {".ts", ".tsx", ".mts", ".mjs", ".json", ".css", ".md", ".example", ".tmpl"}
RENAMES = {"gitignore.tmpl": ".gitignore"}
SKIP_DIRS = {"node_modules", ".next", "coverage", "test-results", "playwright-report"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target")
    parser.add_argument("--name")
    parser.add_argument("--app-name")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    name = args.name or target.name.lower()
    if not KEBAB_RE.match(name):
        parser.error(f"--name {name!r} must be kebab-case")
    app_name = args.app_name or name.replace("-", " ").title()
    if (target / "package.json").exists() and not args.force:
        parser.error(f"{target} already has package.json (use --force to overwrite template files)")

    values = {"__project__": name, "__app_name__": app_name}
    created = 0
    for source in sorted(TEMPLATE.rglob("*")):
        relative = source.relative_to(TEMPLATE)
        if source.is_dir() or SKIP_DIRS & set(relative.parts):
            continue
        destination = target / relative.parent / RENAMES.get(relative.name, relative.name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix in TEXT_SUFFIXES or source.name in RENAMES:
            text = source.read_text(encoding="utf-8")
            for token, value in values.items():
                text = text.replace(token, value)
            destination.write_text(text, encoding="utf-8")
        else:
            shutil.copyfile(source, destination)
        created += 1

    print(f"created {created} files in {target}")
    print("next:\n"
          f"  cd {target}\n"
          "  npm install && cp .env.example .env.local\n"
          "  npm run api:types        # needs the backend running (or API_SCHEMA_URL=path/to/openapi.json)\n"
          "  npm run check            # lint + typecheck + unit tests (coverage >= 90%)\n"
          "  npm run dev")
    return 0


if __name__ == "__main__":
    sys.exit(main())
