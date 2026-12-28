#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "dns.py 14041" 2>/dev/null; pkill -f "legacy_host.py 14042" 2>/dev/null
sleep 1
python3 dns.py 14041 >/dev/null 2>&1 & echo $! > .dns.pid
python3 legacy_host.py 14042 >/dev/null 2>&1 & echo $! > .legacy.pid
sleep 2
curl -s http://127.0.0.1:14041/ | grep -q "Zone Viewer" && echo "Room initialized. Discover the services."
