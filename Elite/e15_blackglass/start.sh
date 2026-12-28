#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "glass.py 14121" 2>/dev/null
sleep 1
python3 glass.py 14121 >/dev/null 2>&1 & echo $! > .glass.pid
sleep 2
curl -s http://127.0.0.1:14121/ | grep -q "BlackGlass" && echo "Room initialized. Discover the services."
