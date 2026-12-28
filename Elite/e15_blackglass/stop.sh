#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
[ -f "$ROOM/.glass.pid" ] && kill $(cat "$ROOM/.glass.pid") 2>/dev/null
pkill -f "glass.py 14121" 2>/dev/null
rm -f "$ROOM"/.glass.pid
echo "Room stopped."
