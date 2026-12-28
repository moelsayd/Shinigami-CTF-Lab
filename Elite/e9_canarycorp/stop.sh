#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .leak.pid .api.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "leak.py 14061" 2>/dev/null; pkill -f "api.py 14062" 2>/dev/null
rm -f "$ROOM"/.leak.pid "$ROOM"/.api.pid
echo "Room stopped."
