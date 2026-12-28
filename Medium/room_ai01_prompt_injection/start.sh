#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
WEB="${LAB_PORT_WEB:-9101}"
API="${LAB_PORT_API:-9102}"
python3 assistant.py "$WEB" >/dev/null 2>&1 &
echo $! > .web.pid
python3 reports_api.py "$API" >/dev/null 2>&1 &
echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:$WEB/" | grep -q ShadeDesk && echo "Assistant gateway on $WEB, reports API on $API"
