#!/usr/bin/env bash
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM_DIR"
python3 vm.py "${LAB_PORT_WEB:-9411}" >/dev/null 2>&1 & echo $! > .web.pid
python3 vault_api.py "${LAB_PORT_API:-9412}" >/dev/null 2>&1 & echo $! > .api.pid
sleep 2
curl -s "http://127.0.0.1:${LAB_PORT_WEB:-9411}/verify?input=nope" | grep -q rejected && echo "vm verifier up, console up"
