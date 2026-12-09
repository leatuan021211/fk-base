#!/usr/bin/env bash
# First Let's Encrypt certificate on a new server (ADR-0004 runbook). Run once:
#   DOMAIN=app.example.com ACME_EMAIL=ops@example.com make cert-init
# nginx cannot start without a certificate, so a short-lived self-signed one is placed
# first, nginx starts and serves the ACME challenge, certbot replaces the placeholder,
# and nginx reloads. Later renewals are done by the certbot service.
set -euo pipefail

: "${DOMAIN:?set DOMAIN}" "${ACME_EMAIL:?set ACME_EMAIL}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
COMPOSE=(docker compose -f compose.yaml -f compose.prod.yaml)
LIVE="/etc/letsencrypt/live/$DOMAIN"
cd "$ROOT"

if "${COMPOSE[@]}" run --rm --entrypoint sh certbot -c "test -f /etc/letsencrypt/renewal/$DOMAIN.conf"; then
  echo "A certificate for $DOMAIN is already managed by certbot; nothing to do."
  exit 0
fi

echo "== placeholder certificate"
"${COMPOSE[@]}" run --rm --entrypoint sh certbot -c "mkdir -p '$LIVE' && openssl req -x509 -nodes -newkey rsa:2048 -days 1 -subj '/CN=$DOMAIN' -keyout '$LIVE/privkey.pem' -out '$LIVE/fullchain.pem'"

echo "== start the stack"
"${COMPOSE[@]}" up -d --build --wait nginx

echo "== request the real certificate"
"${COMPOSE[@]}" run --rm --entrypoint sh certbot -c "rm -rf -- '$LIVE' '/etc/letsencrypt/archive/$DOMAIN' '/etc/letsencrypt/renewal/$DOMAIN.conf'"
"${COMPOSE[@]}" run --rm --entrypoint certbot certbot certonly --webroot -w /var/www/certbot \
  -d "$DOMAIN" --email "$ACME_EMAIL" --agree-tos --no-eff-email --non-interactive

echo "== reload nginx"
"${COMPOSE[@]}" exec nginx nginx -s reload
"${COMPOSE[@]}" up -d --wait
echo "Certificate for $DOMAIN installed; renewals run in the certbot service."
