#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 gate.py "${LAB_PORT_WEB:-9401}" >/dev/null 2>&1 & echo $! > .web.pid
python3 report_api.py "${LAB_PORT_API:-9402}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9401}/license?key=wrong" | grep -q rejected && echo "license gate up, report api up"
