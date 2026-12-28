#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 9404 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_ghost.py 9401 >/dev/null 2>&1 & echo $! > .web.pid
python3 cache_server.py 9402 >/dev/null 2>&1 & echo $! > .cache.pid
python3 realsh.py 9403 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:9401/ | grep -q "GhostCorp Portal" && echo "Room initialized. Discover the services."
