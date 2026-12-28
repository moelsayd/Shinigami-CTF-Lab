#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 10230 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_main.py 10201 >/dev/null 2>&1 & echo $! > .web.pid
python3 internal_api.py 10202 >/dev/null 2>&1 & echo $! > .api.pid
python3 realsh.py 10203 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:10201/ | grep -q "MicroCorp" && echo "Room initialized. Discover the services."
