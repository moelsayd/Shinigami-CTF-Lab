#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 logs.py "${LAB_PORT_WEB:-9301}" >/dev/null 2>&1 & echo $! > .web.pid
python3 case_api.py "${LAB_PORT_API:-9302}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9301}/auth.log" | grep -q Accepted && echo "log archive up, case api up"
