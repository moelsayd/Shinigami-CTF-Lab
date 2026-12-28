#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 9704 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_race.py 9701 >/dev/null 2>&1 & echo $! > .web.pid
python3 realsh.py 9702 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:9701/ | grep -q "FileVault" && echo "Room initialized. Discover the services."
