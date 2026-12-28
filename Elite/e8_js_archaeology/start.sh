#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "web.py 14051" 2>/dev/null; pkill -f "legacy_report.py 14052" 2>/dev/null
sleep 1
python3 web.py 14051 >/dev/null 2>&1 & echo $! > .web.pid
python3 legacy_report.py 14052 >/dev/null 2>&1 & echo $! > .legacy.pid
sleep 2
curl -s http://127.0.0.1:14051/ | grep -q "Corp Marketing" && echo "Room initialized. Discover the services."
