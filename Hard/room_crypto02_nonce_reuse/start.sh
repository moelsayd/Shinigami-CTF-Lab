#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 stream_service.py "${LAB_PORT_WEB:-9611}" >/dev/null 2>&1 & echo $! > .web.pid
python3 admin_api.py "${LAB_PORT_API:-9612}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9611}/nonce" | grep -q fixed-nonce && echo "stream service up, admin api up"
