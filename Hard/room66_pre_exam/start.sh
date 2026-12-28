#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 10130 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 graphql_main.py 10101 >/dev/null 2>&1 & echo $! > .web.pid
python3 async_worker.py 10102 >/dev/null 2>&1 & echo $! > .worker.pid
python3 realsh.py 10103 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:10101/ | grep -q "Ambiguous Corp" && echo "Room initialized. Discover the services."
