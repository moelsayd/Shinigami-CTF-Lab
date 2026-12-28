#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "leak.py 14061" 2>/dev/null; pkill -f "api.py 14062" 2>/dev/null
sleep 1
python3 leak.py 14061 >/dev/null 2>&1 & echo $! > .leak.pid
python3 api.py 14062 >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s http://127.0.0.1:14061/ | grep -q "leak dump" && echo "Room initialized. Discover the services."
