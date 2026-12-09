#!/usr/bin/env bash
# Database backup, restore and restore test (SYS-001 §Deployment).
#   db_backup.sh backup              custom-format pg_dump into $BACKUP_DIR, prune older than $KEEP_DAYS
#   db_backup.sh verify [FILE]       restore FILE (default: newest) into a scratch database and compare
#   db_backup.sh restore FILE --yes  replace the live database's contents with FILE
# Stack: dev by default; prod with COMPOSE_FILES="-f compose.yaml -f compose.prod.yaml".
# Copy $BACKUP_DIR off the host after each backup (rsync/rclone): a backup on the same disk
# does not survive the disk.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$ROOT/backups}"
KEEP_DAYS="${KEEP_DAYS:-14}"
SCRATCH_DB="restore_check"
read -r -a FILES <<<"${COMPOSE_FILES:-}"
compose() { (cd "$ROOT" && docker compose ${FILES[@]+"${FILES[@]}"} "$@"); }
# exec -T reads stdin: commands that need no input get /dev/null, restores get the dump.
in_db() { compose exec -T db sh -c "$1" </dev/null; }
in_db_from() { compose exec -T db sh -c "$1"; }

# Table name and exact row count for every table in the public schema of database $1.
table_counts() {
  in_db "psql -U \"\$POSTGRES_USER\" -d $1 -Atc \"
    SELECT format('SELECT %L || '' '' || count(*) FROM %I.%I;', tablename, schemaname, tablename)
    FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename\" \
    | psql -U \"\$POSTGRES_USER\" -d $1 -At"
}

newest() { ls -1t "$BACKUP_DIR"/*.dump 2>/dev/null | head -1; }

case "${1:-}" in
  backup)
    mkdir -p "$BACKUP_DIR"
    file="$BACKUP_DIR/fkskills-$(date -u +%Y%m%dT%H%M%SZ).dump"
    in_db 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --format=custom --no-owner' > "$file.partial"
    mv "$file.partial" "$file"
    find "$BACKUP_DIR" -name 'fkskills-*.dump' -type f -mtime +"$KEEP_DAYS" -print -delete | sed 's/^/pruned  /'
    echo "backup  $file ($(wc -c < "$file" | tr -d ' ') bytes)"
    ;;
  verify)
    file="${2:-$(newest)}"
    [[ -f "$file" ]] || { echo "no backup file to verify" >&2; exit 1; }
    live_db="$(in_db 'printf %s "$POSTGRES_DB"')"
    in_db "dropdb -U \"\$POSTGRES_USER\" --if-exists $SCRATCH_DB && createdb -U \"\$POSTGRES_USER\" $SCRATCH_DB"
    in_db_from "pg_restore -U \"\$POSTGRES_USER\" -d $SCRATCH_DB --no-owner --exit-on-error" < "$file"
    restored="$(table_counts "$SCRATCH_DB")"
    in_db "dropdb -U \"\$POSTGRES_USER\" $SCRATCH_DB"
    [[ -n "$restored" ]] || { echo "verify FAIL: no tables restored from $file" >&2; exit 1; }
    echo "$restored" | sed 's/^/restored  /'
    if [[ -n "${2:-}" ]]; then
      echo "verify  ok: $file restores ($(wc -l <<<"$restored" | tr -d ' ') tables)"
    else
      live="$(table_counts "$live_db")"
      [[ "$restored" == "$live" ]] || { echo "verify FAIL: restored tables or row counts differ from $live_db (changed since the backup?)" >&2; exit 1; }
      echo "verify  ok: $file matches $live_db table by table"
    fi
    ;;
  restore)
    file="${2:-}"
    [[ -f "$file" ]] || { echo "usage: db_backup.sh restore FILE --yes" >&2; exit 2; }
    [[ "${3:-}" == "--yes" ]] || { echo "restore replaces the live database's contents; add --yes to confirm" >&2; exit 2; }
    compose stop api web >/dev/null 2>&1 || true
    in_db_from 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner --exit-on-error' < "$file"
    compose up -d --wait api web >/dev/null 2>&1 </dev/null
    echo "restore  ok: $file"
    ;;
  *)
    sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
