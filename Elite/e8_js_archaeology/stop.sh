#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .web.pid .legacy.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "web.py 14051" 2>/dev/null; pkill -f "legacy_report.py 14052" 2>/dev/null
rm -f "$ROOM"/.web.pid "$ROOM"/.legacy.pid
echo "Room stopped."
