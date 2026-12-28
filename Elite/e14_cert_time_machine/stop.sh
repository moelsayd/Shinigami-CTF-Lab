#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .ct.pid .admin.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "ct.py 14111" 2>/dev/null; pkill -f "legacy_admin.py 14112" 2>/dev/null
rm -f "$ROOM"/.ct.pid "$ROOM"/.admin.pid
echo "Room stopped."
