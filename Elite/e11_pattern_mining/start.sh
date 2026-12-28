#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "hr.py 14081" 2>/dev/null; pkill -f "sso.py 14082" 2>/dev/null
sleep 1
python3 hr.py 14081 >/dev/null 2>&1 & echo $! > .hr.pid
python3 sso.py 14082 >/dev/null 2>&1 & echo $! > .sso.pid
sleep 2
curl -s http://127.0.0.1:14081/ | grep -q "Org chart" && echo "Room initialized. Discover the services."
