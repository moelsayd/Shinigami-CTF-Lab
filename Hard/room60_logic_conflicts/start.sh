#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 9504 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_logic.py 9501 >/dev/null 2>&1 & echo $! > .web.pid
python3 xxe_server.py 9502 >/dev/null 2>&1 & echo $! > .xxe.pid
python3 realsh.py 9503 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:9501/ | grep -q "BizLogic Corp" && echo "Room initialized. Discover the services."
