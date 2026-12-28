#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
# v2: this room shipped without a stop.sh, so its static server stayed up and
# the next room could not use the port.
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "$ROOM_DIR/.server.pid" ] && kill "$(cat "$ROOM_DIR/.server.pid")" 2>/dev/null
pkill -f "http.server ${LAB_PORT_WEB:-6064}" 2>/dev/null
rm -f "$ROOM_DIR/.server.pid"
echo "Room stopped."
