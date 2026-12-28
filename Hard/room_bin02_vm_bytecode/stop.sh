#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "$ROOM_DIR/.web.pid" ] && kill "$(cat "$ROOM_DIR/.web.pid")" 2>/dev/null
[ -f "$ROOM_DIR/.api.pid" ] && kill "$(cat "$ROOM_DIR/.api.pid")" 2>/dev/null
rm -f "$ROOM_DIR/.web.pid" "$ROOM_DIR/.api.pid"
echo "Room stopped."
