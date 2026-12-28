#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
[ -f "$ROOM/.server.pid" ] && kill $(cat "$ROOM/.server.pid") 2>/dev/null
pkill -f "python3 blind_server.py 7201" 2>/dev/null
rm -f "$ROOM/.server.pid"
echo "Room stopped."
