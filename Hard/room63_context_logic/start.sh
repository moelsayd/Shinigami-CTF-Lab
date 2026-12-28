#!/usr/bin/env bash
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
rm -rf "$ROOM/home"
python3 vault.py 9804 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_context.py 9801 >/dev/null 2>&1 & echo $! > .web.pid
python3 yaml_server.py 9802 >/dev/null 2>&1 & echo $! > .yaml.pid
python3 realsh.py 9803 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:9801/ | grep -q "ContextCorp" && echo "Room initialized. Discover the services."
