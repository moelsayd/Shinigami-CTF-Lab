#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 registry.py "${LAB_PORT_WEB:-9211}" >/dev/null 2>&1 & echo $! > .web.pid
python3 ci.py "${LAB_PORT_API:-9212}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9211}/keys" | grep -q dev && echo "registry up, ci runner up"
