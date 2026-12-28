#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 assistant.py "${LAB_PORT_WEB:-9131}" >/dev/null 2>&1 & echo $! > .web.pid
python3 models_api.py "${LAB_PORT_API:-9132}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9131}/" | grep -q Vela && echo "assistant up, model edge up"
