#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "board.py 14131" 2>/dev/null; pkill -f "appendix.py 14132" 2>/dev/null
sleep 1
python3 board.py 14131 >/dev/null 2>&1 & echo $! > .board.pid
python3 appendix.py 14132 >/dev/null 2>&1 & echo $! > .app.pid
sleep 2
curl -s http://127.0.0.1:14131/ | grep -q "Board portal" && echo "Room initialized. Discover the services."
