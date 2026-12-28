#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 gateway.py "${LAB_PORT_WEB:-9141}" >/dev/null 2>&1 & echo $! > .web.pid
python3 vector_db.py "${LAB_PORT_API:-9142}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9141}/collections" | grep -q support-memory && echo "gateway up, vector store up"
