#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 10050 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_main.py 10010 >/dev/null 2>&1 & echo $! > .web.pid
python3 api_internal.py 10020 >/dev/null 2>&1 & echo $! > .api.pid
python3 ws_server.py 10040 >/dev/null 2>&1 & echo $! > .ws.pid
python3 realsh.py 10030 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:10010/ | grep -q "ShadowApp" && echo "Room initialized. Discover the services."
