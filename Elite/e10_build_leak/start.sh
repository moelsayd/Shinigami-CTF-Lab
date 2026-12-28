#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "ci.py 14071" 2>/dev/null; pkill -f "registry.py 14072" 2>/dev/null
sleep 1
python3 ci.py 14071 >/dev/null 2>&1 & echo $! > .ci.pid
python3 registry.py 14072 >/dev/null 2>&1 & echo $! > .reg.pid
sleep 2
curl -s http://127.0.0.1:14071/ | grep -q "CI log archive" && echo "Room initialized. Discover the services."
