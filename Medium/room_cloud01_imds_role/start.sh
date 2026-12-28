#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 metadata.py "${LAB_PORT_WEB:-9501}" >/dev/null 2>&1 & echo $! > .web.pid
python3 storage.py "${LAB_PORT_API:-9502}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9501}/latest/meta-data/iam/security-credentials" | grep -q reports-reader && echo "metadata up, storage up"
