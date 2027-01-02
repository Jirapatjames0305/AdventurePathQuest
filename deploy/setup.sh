#!/bin/bash
# Installs or updates the game server on Ubuntu or Debian (x86-64). Run it from
# the folder that tools/build_release.py made (out/server):
#   sudo ./setup.sh
# Accounts and heroes are in /var/lib/frontier and survive an update.
set -euo pipefail
cd "$(dirname "$0")"
PORT=24565
DATA=/var/lib/frontier

[ "$(id -u)" = 0 ] || { echo "Run it with sudo"; exit 1; }
command -v sqlite3 >/dev/null || { apt-get update -q && apt-get install -yq sqlite3; }
id frontier >/dev/null 2>&1 || useradd --system --home-dir $DATA --shell /usr/sbin/nologin frontier
install -d -o frontier -g frontier -m 700 $DATA $DATA/backups

systemctl stop frontier 2>/dev/null || true
[ ! -f $DATA/server.db ] || ./backup.sh
rm -rf /opt/frontier
install -d /opt/frontier
cp -R game/. /opt/frontier/
install -m 755 backup.sh /opt/frontier/backup.sh
chmod 755 "/opt/frontier/THE FRONTIER.x86_64"
install -m 644 frontier.service frontier-backup.service frontier-backup.timer /etc/systemd/system/

if command -v ufw >/dev/null; then ufw allow $PORT/udp; fi
systemctl daemon-reload
systemctl enable frontier frontier-backup.timer
systemctl restart frontier frontier-backup.timer

for _ in $(seq 30); do [ -f $DATA/server.crt ] && break; sleep 1; done
systemctl --no-pager --lines=5 status frontier
echo
echo "Open UDP port $PORT in the firewall of the hosting company too."
echo "Build the players' game with a copy of $DATA/server.crt (never server.key)."
