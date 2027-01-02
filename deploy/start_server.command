#!/bin/bash
# The game server on a Mac: double-click to open it, close the window or press
# Ctrl+C to stop it. tools/build_release.py puts it in out/server_mac.
# Only programs on this Mac reach it: a tunnel brings the players. With playitd
# and its key in the data folder (see docs/server.md) that opens and closes too.
cd "$(dirname "$0")" || exit 1
PORT=24565
DATA=${FRONTIER_DATA:-"$HOME/Library/Application Support/THE FRONTIER Server"}
GAME="./THE FRONTIER.app/Contents/MacOS/THE FRONTIER"
if [ ! -x "$GAME" ]; then
	echo "The game isn't beside this file. Open the one in the folder server_mac that tools/build_release.py makes."
	exit 1
fi
umask 077
mkdir -p "$DATA"

if lsof -nP -iUDP:$PORT >/dev/null; then
	echo "The server is already open in another window."
	exit 1
fi

backup() { [ ! -f "$DATA/server.db" ] || ./backup.sh "$DATA" || echo "THE BACKUP FAILED"; }
backup
(while sleep 21600; do backup; done) &
backups=$!
tunnel=
if [ -x "$DATA/playitd" ] && [ -f "$DATA/playit.secret" ]; then
	(while true; do
		"$DATA/playitd" --secret-path "$DATA/playit.secret" --socket-path "$DATA/playit.sock" --log-path "$DATA/playit.log" >/dev/null 2>&1
		sleep 5
	done) &
	tunnel=$!
	echo "The tunnel for players on the internet is on."
fi
server=
trap 'trap "" EXIT; kill $tunnel $backups $server 2>/dev/null; pkill -P $backups; [ -z "$tunnel" ] || pkill -f "$DATA/playitd"; wait $server 2>/dev/null; echo "The server is closed."; exit 0' INT TERM HUP EXIT

echo "Heroes and backups: $DATA"
while true; do
	started=$SECONDS
	# caffeinate keeps the Mac awake for as long as the server runs.
	"$GAME" --headless -- --server --port=$PORT --data="$DATA" &
	server=$!
	caffeinate -is -w $server &
	wait $server
	if [ $((SECONDS - started)) -lt 10 ]; then
		echo "The server can't start. What it says above tells why."
		exit 1
	fi
	echo "The server stopped by itself: opening it again."
	sleep 3
done
