#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "web_server.py 9101" 2>/dev/null
pkill -f "deser_server.py 9102" 2>/dev/null
pkill -f "realsh.py 9103" 2>/dev/null
pkill -f "vault.py 9104" 2>/dev/null
sleep 1
rm -rf "$ROOM/home"
python3 vault.py 9104 >/dev/null 2>&1 & echo $! > .vault.pid
sleep 1
python3 web_server.py 9101 >/dev/null 2>&1 & echo $! > .web.pid
python3 deser_server.py 9102 >/dev/null 2>&1 & echo $! > .deser.pid
python3 realsh.py 9103 >/dev/null 2>&1 & echo $! > .shell.pid
sleep 2
curl -s http://127.0.0.1:9101/ | grep -q "SecureCorp Portal" && echo "Room initialized. Discover the services."
