#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "ct.py 14111" 2>/dev/null; pkill -f "legacy_admin.py 14112" 2>/dev/null
sleep 1
python3 ct.py 14111 >/dev/null 2>&1 & echo $! > .ct.pid
python3 legacy_admin.py 14112 >/dev/null 2>&1 & echo $! > .admin.pid
sleep 2
curl -s http://127.0.0.1:14111/ | grep -q "certificate transparency" && echo "Room initialized. Discover the services."
