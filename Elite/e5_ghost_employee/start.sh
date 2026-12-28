#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "directory.py 14021" 2>/dev/null; pkill -f "legacy_api.py 14022" 2>/dev/null
sleep 1
python3 directory.py 14021 >/dev/null 2>&1 & echo $! > .dir.pid
python3 legacy_api.py 14022 >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s http://127.0.0.1:14021/ | grep -q "Corp Directory" && echo "Room initialized. Discover the services."
