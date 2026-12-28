#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 lockfile.py "${LAB_PORT_WEB:-9221}" >/dev/null 2>&1 & echo $! > .web.pid
python3 builder.py "${LAB_PORT_API:-9222}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9221}/lock" | grep -q telemetry && echo "lockfile service up, builder up"
