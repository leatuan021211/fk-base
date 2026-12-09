#!/bin/sh
# Run by the nginx image entrypoint before nginx starts: reload every 6 h so renewed
# certificates (written by the certbot service) are picked up without a restart.
set -eu
(
  while :; do
    sleep 6h
    nginx -s reload
  done
) &
