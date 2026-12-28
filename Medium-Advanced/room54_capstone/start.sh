#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
printf '0p3r4t0rP@ss\n' > "$ROOM/ssh_pass.txt"
python3 vault.py 12050 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_main.py 8801 >/dev/null 2>&1 & echo $! > .web.pid
python3 api_internal.py 8802 >/dev/null 2>&1 & echo $! > .api.pid
python3 realsh.py 12005 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:8801/ | grep -q "NeoCorp Main" && echo "Room initialized. Discover the services."
