#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
compose_file="$script_dir/../docker-compose.prod.yml"
env_file="$script_dir/../.env.production"
docker compose --env-file "$env_file" -f "$compose_file" --profile tools run --rm certbot \
  renew --webroot -w /var/www/certbot
docker compose --env-file "$env_file" -f "$compose_file" exec -T web nginx -s reload
