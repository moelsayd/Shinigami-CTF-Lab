#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
# v2: start.sh was empty in the shipped repo - the room could never start, and
# because rooms unlock in order it also locked the rest of the Medium level.
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOM_DIR/.server.pid"
PORT=${LAB_PORT_WEB:-6068}

pkill -f "python3 file_server.py $PORT" 2>/dev/null
sleep 1
cd "$ROOM_DIR" || exit 1
python3 file_server.py "$PORT" &>/dev/null &
NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

for _ in 1 2 3 4 5 6 7 8 9 10; do
    if curl -s --connect-timeout 2 "http://127.0.0.1:$PORT/" >/dev/null 2>&1; then
        echo "✅ Upload portal running on http://127.0.0.1:$PORT"
        exit 0
    fi
    sleep 1
done
echo "❌ file_server.py did not come up on $PORT"
kill "$NEW_PID" 2>/dev/null
rm -f "$PID_FILE"
exit 1
