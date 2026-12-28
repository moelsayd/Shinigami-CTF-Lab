#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
# v2: start.sh was empty in the shipped repo (the room never started).
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
WEB_PORT=${LAB_PORT_WEB:-6070}
TCP_PORT=${LAB_PORT_TCP:-6071}

pkill -f "python3 jwt_server.py $WEB_PORT" 2>/dev/null
pkill -f "python3 tcp_server.py $TCP_PORT" 2>/dev/null
sleep 1
cd "$ROOM_DIR" || exit 1
python3 jwt_server.py "$WEB_PORT" &>/dev/null &
echo $! > .pid_web
python3 tcp_server.py "$TCP_PORT" &>/dev/null &
echo $! > .pid_tcp

ok=1
for _ in 1 2 3 4 5 6 7 8 9 10; do
    if curl -s --connect-timeout 2 "http://127.0.0.1:$WEB_PORT/" >/dev/null 2>&1 && nc -z 127.0.0.1 "$TCP_PORT" 2>/dev/null; then
        ok=0
        break
    fi
    sleep 1
done
if [ $ok -eq 0 ]; then
    echo "✅ Web on http://127.0.0.1:$WEB_PORT  |  internal service on 127.0.0.1:$TCP_PORT"
    exit 0
fi
echo "❌ services did not come up"
exit 1
