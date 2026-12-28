#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 12070 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_server.py 9601 >/dev/null 2>&1 & echo $! > .web.pid
python3 padding_oracle.py 9602 >/dev/null 2>&1 & echo $! > .oracle.pid
python3 realsh.py 12007 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:9601/ | grep -q "FileCorp" && echo "Room initialized. Discover the services."
