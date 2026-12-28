#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 10960 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_main.py 10901 >/dev/null 2>&1 & echo $! > .web.pid
python3 monitor_api.py 10922 >/dev/null 2>&1 & echo $! > .mon.pid
python3 transaction_worker.py 10933 >/dev/null 2>&1 & echo $! > .work.pid
python3 realsh.py 10944 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:10901/ | grep -q "FinCorp" && echo "Room initialized. Discover the services."
