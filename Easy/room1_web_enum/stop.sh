#!/usr/bin/env bash
# pkill is optional on this device: labctl cleans room processes itself
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$ROOM_DIR/.server.pid"
echo "🛑 إيقاف الخادم..."
[ -f "$PID_FILE" ] && kill $(cat "$PID_FILE") 2>/dev/null
pkill -f "python3 -m http.server 8080" 2>/dev/null
rm -f "$PID_FILE"
echo "✅ تم."
