#!/bin/bash
# A copy of the database that is whole even while people play; keeps 14 days,
# and the server's key with it: without the key no player could connect again.
set -euo pipefail
umask 077
DATA=${1:-/var/lib/frontier}
to=$DATA/backups/$(date +%Y-%m-%d_%H%M%S)
mkdir -p "$to"
sqlite3 "$DATA/server.db" ".backup '$to/server.db'"
[ "$(sqlite3 "$to/server.db" 'PRAGMA integrity_check;')" = ok ]
cp "$DATA/server.key" "$DATA/server.crt" "$to/"
if [ "$(id -u)" = 0 ]; then chown -R frontier:frontier $DATA/backups; fi
find "$DATA/backups" -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
