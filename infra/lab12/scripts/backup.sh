#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
compose_file="$script_dir/../docker-compose.prod.yml"
env_file="$script_dir/../.env.production"
backup_dir="$script_dir/../backups"
mkdir -p "$backup_dir"
chmod 700 "$backup_dir"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
backup_file="$backup_dir/booknest-$timestamp.sql.gz"

docker compose --env-file "$env_file" -f "$compose_file" exec -T db \
  sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' | gzip > "$backup_file"
chmod 600 "$backup_file"
echo "Backup written: $backup_file"
