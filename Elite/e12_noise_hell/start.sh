#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "noise.py 14091" 2>/dev/null; pkill -f "audit.py 14092" 2>/dev/null
sleep 1
python3 noise.py 14091 >/dev/null 2>&1 & echo $! > .noise.pid
python3 audit.py 14092 >/dev/null 2>&1 & echo $! > .audit.pid
sleep 2
curl -s "http://127.0.0.1:14091/search?q=record" | grep -q "results" && echo "Room initialized. Discover the services."
