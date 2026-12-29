#!/usr/bin/env bash
# Smoke test of the production stack (SYS-001 §Testing strategy, TASK-004):
# builds the images, starts compose.yaml + compose.prod.yaml as a separate project with
# a self-signed certificate for localhost, then checks health, TLS, the HTTP redirect,
# the BFF path to the api, static assets, rule D1 and the security headers.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PROJECT="fkskills-smoke"
HTTP_PORT="${SMOKE_HTTP_PORT:-8080}"
HTTPS_PORT="${SMOKE_HTTPS_PORT:-8443}"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/fkskills-smoke.XXXXXX")"
COMPOSE=(docker compose -p "$PROJECT" -f compose.yaml -f compose.prod.yaml -f infra/smoke/compose.smoke.yaml)

cleanup() {
  (cd "$ROOT" && "${COMPOSE[@]}" down -v --remove-orphans >/dev/null 2>&1) || true
  rm -rf -- "${WORK:?}"
}
trap cleanup EXIT

fail() { echo "SMOKE FAIL  $*" >&2; exit 1; }
pass() { echo "ok    $*"; }

# Throwaway credentials and a certificate laid out like Let's Encrypt's live/ folder.
mkdir -p "$WORK/env" "$WORK/certs/live/localhost"
password="$(openssl rand -hex 16)"
cat > "$WORK/env/db.prod.env" <<ENV
POSTGRES_USER=app
POSTGRES_PASSWORD=${password}
POSTGRES_DB=fkskills-api
ENV
cat > "$WORK/env/api.prod.env" <<ENV
APP_ENVIRONMENT=production
APP_DATABASE_URL=postgresql+asyncpg://app:${password}@db:5432/fkskills-api
ENV
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost" \
  -keyout "$WORK/certs/live/localhost/privkey.pem" -out "$WORK/certs/live/localhost/fullchain.pem" 2>/dev/null
chmod 644 "$WORK/certs/live/localhost/privkey.pem"  # read by nginx inside the container
CA="$WORK/certs/live/localhost/fullchain.pem"

export ENV_DIR="$WORK/env" SMOKE_CERTS="$WORK/certs" DOMAIN=localhost HTTP_PORT HTTPS_PORT

cd "$ROOT"
echo "== build and start ($PROJECT)"
"${COMPOSE[@]}" up -d --build --wait --quiet-pull || { "${COMPOSE[@]}" ps -a; "${COMPOSE[@]}" logs --tail=40; fail "stack did not become healthy"; }
pass "all services healthy; migrate exited 0"

base="https://localhost:$HTTPS_PORT"
page="$(curl -sS --cacert "$CA" "$base/")" || fail "HTTPS request failed"
pass "TLS handshake with the certificate for localhost"
{ grep -qF 'data-tone="success"' <<<"$page" || grep -qF 'data-tone\":\"success' <<<"$page"; } || fail "home page does not report the api as ready (BFF path broken)"
pass "web reaches api over the internal network"

asset="$(grep -o '/_next/static/[^"\\]*\.css' <<<"$page" | head -1)"
[[ -n "$asset" ]] || fail "no static asset referenced by the home page"
code="$(curl -sS -o /dev/null -w '%{http_code}' --cacert "$CA" "$base$asset")"
[[ "$code" == 200 ]] || fail "static asset $asset returned $code"
pass "static asset served ($asset)"

location="$(curl -sS -o /dev/null -w '%{http_code} %{redirect_url}' "http://localhost:$HTTP_PORT/some/path")"
[[ "$location" == "301 https://localhost/some/path" ]] || fail "HTTP redirect was '$location'"
pass "HTTP redirects to HTTPS"

published="$("${COMPOSE[@]}" ps --format '{{.Service}} {{.Ports}}' | grep -v '^nginx ' | grep -e '->' || true)"
[[ -z "$published" ]] || fail "host ports published outside nginx: $published"
pass "only nginx publishes ports (D1)"

echo "== backup and restore test"
COMPOSE_PROJECT_NAME="$PROJECT" COMPOSE_FILES="-f compose.yaml -f compose.prod.yaml -f infra/smoke/compose.smoke.yaml" \
  BACKUP_DIR="$WORK/backups" bash infra/scripts/db_backup.sh backup </dev/null >/dev/null || fail "backup failed"
COMPOSE_PROJECT_NAME="$PROJECT" COMPOSE_FILES="-f compose.yaml -f compose.prod.yaml -f infra/smoke/compose.smoke.yaml" \
  BACKUP_DIR="$WORK/backups" bash infra/scripts/db_backup.sh verify </dev/null >/dev/null 2>&1 || fail "backup does not restore"
pass "backup restores into a scratch database and matches"

echo "== headercheck --prod $base"
SSL_CERT_FILE="$CA" python3 .claude/skills/fk-security/dast/scripts/headercheck.py --prod "$base/" || fail "headercheck found high or medium issues"
pass "security headers"
echo "SMOKE PASS"
