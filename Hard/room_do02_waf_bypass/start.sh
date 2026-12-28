#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 waf.py "${LAB_PORT_WEB:-9311}" >/dev/null 2>&1 & echo $! > .web.pid
python3 api.py "${LAB_PORT_API:-9312}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9311}/api?id=1" | grep -q "row one" && echo "edge up, reporting api up"
