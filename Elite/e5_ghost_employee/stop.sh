#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .dir.pid .api.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "directory.py 14021" 2>/dev/null; pkill -f "legacy_api.py 14022" 2>/dev/null
rm -f "$ROOM"/.dir.pid "$ROOM"/.api.pid
echo "Room stopped."
