#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 rsa_service.py "${LAB_PORT_WEB:-9601}" >/dev/null 2>&1 & echo $! > .web.pid
python3 licence_api.py "${LAB_PORT_API:-9602}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9601}/pubkey" | grep -q ciphertext -o >/dev/null 2>&1 || true
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9601}/pubkey" | grep -q '"n"' && echo "rsa service up, licence api up"
