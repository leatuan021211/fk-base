#!/usr/bin/env bash
# Frontend API types from the backend's OpenAPI, without a running server (ADR-0003).
#   api_types.sh write   regenerate frontend/src/lib/api/schema.d.ts
#   api_types.sh check   exit 1 when the committed types differ from the backend contract
set -euo pipefail

mode="${1:-check}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TYPES="$ROOT/frontend/src/lib/api/schema.d.ts"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/fkskills-types.XXXXXX")"
trap 'rm -rf -- "${WORK:?}"' EXIT

# create_app builds the OpenAPI document without touching the database.
(cd "$ROOT/backend" && uv run --quiet python -c "
import json
from app.core.config import Settings
from app.main import create_app
settings = Settings(database_url='postgresql+asyncpg://openapi:openapi@localhost/openapi')
print(json.dumps(create_app(settings).openapi()))
") > "$WORK/openapi.json"

(cd "$ROOT/frontend" && npx --no-install openapi-typescript "$WORK/openapi.json" -o "$WORK/schema.d.ts" >/dev/null 2>&1)

case "$mode" in
  write)
    cp "$WORK/schema.d.ts" "$TYPES"
    echo "api types: wrote ${TYPES#"$ROOT/"}"
    ;;
  check)
    if ! diff -u "$TYPES" "$WORK/schema.d.ts" > "$WORK/diff"; then
      head -40 "$WORK/diff"
      echo "api types: frontend/src/lib/api/schema.d.ts is out of date; run make types and commit it" >&2
      exit 1
    fi
    echo "api types: in sync with the backend contract"
    ;;
  *)
    echo "usage: api_types.sh write|check" >&2
    exit 2
    ;;
esac
