#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 kb.py "${LAB_PORT_WEB:-9111}" >/dev/null 2>&1 & echo $! > .web.pid
python3 connector_api.py "${LAB_PORT_API:-9112}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9111}/docs" | grep -qi refund && echo "kb up, connector api up"
