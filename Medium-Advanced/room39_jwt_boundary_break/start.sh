#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOM"
pkill -f "python3 jwt_boundary.py 7082" 2>/dev/null
sleep 1
python3 jwt_boundary.py 7082 >/dev/null 2>&1 &
echo $! > .server.pid
sleep 2
if curl -s --connect-timeout 2 http://127.0.0.1:7082/ | grep -q "JWT Boundary"; then
    echo "Room initialized. Discover the services."
else
    echo "Room start failed. Check logs."
fi
