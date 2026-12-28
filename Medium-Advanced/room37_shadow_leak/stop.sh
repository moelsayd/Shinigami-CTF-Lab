#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
if [ -f "$ROOM/.server.pid" ]; then
    kill $(cat "$ROOM/.server.pid") 2>/dev/null
fi
pkill -f "python3 web_server.py 7080" 2>/dev/null
rm -f "$ROOM/.server.pid"
echo "Room stopped."
