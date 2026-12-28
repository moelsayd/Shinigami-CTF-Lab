#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .noise.pid .audit.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "noise.py 14091" 2>/dev/null; pkill -f "audit.py 14092" 2>/dev/null
rm -f "$ROOM"/.noise.pid "$ROOM"/.audit.pid
echo "Room stopped."
