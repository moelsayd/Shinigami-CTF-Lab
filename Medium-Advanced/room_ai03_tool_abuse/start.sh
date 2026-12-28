#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 agent.py "${LAB_PORT_WEB:-9121}" >/dev/null 2>&1 & echo $! > .web.pid
python3 index_api.py "${LAB_PORT_API:-9122}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9121}/" | grep -q "agent gateway" && echo "agent gateway up, index api up"
