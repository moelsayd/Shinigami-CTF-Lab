#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .hr.pid .sso.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "hr.py 14081" 2>/dev/null; pkill -f "sso.py 14082" 2>/dev/null
rm -f "$ROOM"/.hr.pid "$ROOM"/.sso.pid
echo "Room stopped."
