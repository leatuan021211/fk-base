#!/usr/bin/env python3
"""Add CRUD screens for a backend resource to an fk-frontend/scaffold project: list (paginated,
empty state, status message), create, edit (404 -> not found), delete (confirm), with a
server-only DAL typed from the backend OpenAPI, Server Actions mapping backend errors to
fields, EN/VI messages, navigation entry, unit tests and an e2e journey.

usage: new_screen.py ENTITY [--plural PLURAL] --en LABEL --en-plural LABELS --vi LABEL [--root DIR]

  ENTITY  singular snake_case, the same name as the backend feature (fk-backend/feature), e.g. product
  --vi    Vietnamese label, e.g. "sản phẩm"

Run `npm run api:types` first so src/lib/api/schema.d.ts has the backend's paths. Stdlib only.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"
SNAKE_RE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
SUFFIX = ".tmpl"
# Stands in for the Next.js dynamic route folder: a plugin zip may not hold [ or ] in a path.
ROUTE_SEGMENT = ("__entity_id_segment__", "[__entity___id]")
NAV_FILE = Path("src/lib/navigation.ts")
SCHEMA_FILE = Path("src/lib/api/schema.d.ts")
MESSAGES_DIR = Path("src/messages")
NAV_MARKER = "// [fk-next-screen] nav items"


def pascal(snake: str) -> str:
    return "".join(part.capitalize() for part in snake.split("_"))


def camel(snake: str) -> str:
    value = pascal(snake)
    return value[:1].lower() + value[1:]


def capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def tokens(entity: str, plural: str, en: str, en_plural: str, vi: str) -> dict[str, str]:
    # Ordered so that no token is replaced inside a longer one.
    return {
        "__entities_kebab__": plural.replace("_", "-"),
        "__entitiesCamel__": camel(plural),
        "__entityCamel__": camel(entity),
        "__entities__": plural,
        "__Entities__": pascal(plural),
        "__ENTITY__": entity.upper(),
        "__Entity__": pascal(entity),
        "__entity__": entity,
        "__Labels_en__": capital(en_plural),
        "__labels_en__": en_plural,
        "__Label_en__": capital(en),
        "__label_en__": en,
        "__Label_vi__": capital(vi),
        "__label_vi__": vi,
    }


def render(text: str, values: dict[str, str]) -> str:
    for token, value in values.items():
        text = text.replace(token, value)
    return text


def merge(target: dict, extra: dict, path: str = "") -> None:
    for key, value in extra.items():
        if isinstance(value, dict):
            merge(target.setdefault(key, {}), value, f"{path}{key}.")
        elif key in target and target[key] != value:
            sys.exit(f"message key {path}{key} already exists with another text; merge it by hand")
        else:
            target[key] = value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("entity")
    parser.add_argument("--plural")
    parser.add_argument("--en", required=True)
    parser.add_argument("--en-plural", required=True)
    parser.add_argument("--vi", required=True)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    entity, plural = args.entity, args.plural or f"{args.entity}s"
    for name in (entity, plural):
        if not SNAKE_RE.match(name):
            parser.error(f"{name!r} must be snake_case")
    root = Path(args.root).resolve()
    if not (root / NAV_FILE).exists():
        parser.error(f"{root} is not an fk-frontend/scaffold project ({NAV_FILE} missing)")
    if (root / "src/features" / entity).exists():
        parser.error(f"src/features/{entity} already exists")

    values = tokens(entity, plural, args.en, args.en_plural, args.vi)
    schema = (root / SCHEMA_FILE).read_text(encoding="utf-8") if (root / SCHEMA_FILE).exists() else ""
    collection = f'"/api/v1/{values["__entities_kebab__"]}"'
    if collection not in schema:
        print(f"warning: {SCHEMA_FILE} has no {collection} path. Add the backend feature, run "
              "`npm run api:types`, then typecheck.")

    written = []
    for source in sorted(TEMPLATE.rglob(f"*{SUFFIX}")):
        relative = Path(render(str(source.relative_to(TEMPLATE)).replace(*ROUTE_SEGMENT), values).removesuffix(SUFFIX))
        if relative.parts[0] == "messages":
            continue
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(render(source.read_text(encoding="utf-8"), values), encoding="utf-8")
        written.append(relative)

    for locale_file in sorted((TEMPLATE / "messages").glob(f"*.json{SUFFIX}")):
        catalogue_path = root / MESSAGES_DIR / locale_file.name.removesuffix(SUFFIX)
        catalogue = json.loads(catalogue_path.read_text(encoding="utf-8"))
        merge(catalogue, json.loads(render(locale_file.read_text(encoding="utf-8"), values)))
        catalogue_path.write_text(json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(catalogue_path.relative_to(root))

    nav_path = root / NAV_FILE
    nav = nav_path.read_text(encoding="utf-8")
    item = f'  {{ href: "/{values["__entities_kebab__"]}", labelKey: "{values["__entitiesCamel__"]}" }},'
    if NAV_MARKER not in nav:
        sys.exit(f"marker '{NAV_MARKER}' not found in {NAV_FILE}; add the nav item by hand")
    if item not in nav:
        nav_path.write_text(nav.replace(f"  {NAV_MARKER}", f"{item}\n  {NAV_MARKER}", 1), encoding="utf-8")
    written.append(NAV_FILE)

    eslint = root / "node_modules" / ".bin" / "eslint"  # the project's own copy; never npx-download one
    if eslint.exists():
        code_files = [str(root / p) for p in written if p.suffix in {".ts", ".tsx"}]
        subprocess.run([str(eslint), "--fix", *code_files], cwd=root, check=False, capture_output=True)
    else:
        print("eslint not installed (npm install first): run `npm run lint -- --fix` yourself")
    prettier = root / "node_modules" / ".bin" / "prettier"
    if prettier.exists():
        files = [str(root / p) for p in written]
        subprocess.run([str(prettier), "--write", "--ignore-unknown", *files], cwd=root, check=False, capture_output=True)
    else:
        print("prettier not installed (npm install first): run `npm run format` yourself")
    print("\n".join(f"  + {path}" for path in written))
    print("next:\n  npm run typecheck && npm run lint && npm run format:check && npm test\n"
          "  E2E_BACKEND=1 npm run e2e -- --project=chromium   # with the backend running\n"
          "  then reshape fields, columns and copy to the UI/WF docs (see fk-frontend/screen)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
