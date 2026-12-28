#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .board.pid .app.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "board.py 14131" 2>/dev/null; pkill -f "appendix.py 14132" 2>/dev/null
rm -f "$ROOM"/.board.pid "$ROOM"/.app.pid
echo "Room stopped."
