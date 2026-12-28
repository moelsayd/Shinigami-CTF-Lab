#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 leak.py "${LAB_PORT_WEB:-9321}" >/dev/null 2>&1 & echo $! > .web.pid
python3 auth.py "${LAB_PORT_API:-9322}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9321}/leaked" | grep -q ops.deploy && echo "leak archive up, auth up"
