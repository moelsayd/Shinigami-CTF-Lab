#!/usr/bin/env bash
command -v pkill >/dev/null 2>&1 || pkill() { :; }
ROOM="$(cd "$(dirname "$0")" && pwd)"
for f in .ci.pid .reg.pid; do [ -f "$ROOM/$f" ] && kill $(cat "$ROOM/$f") 2>/dev/null; done
pkill -f "ci.py 14071" 2>/dev/null; pkill -f "registry.py 14072" 2>/dev/null
rm -f "$ROOM"/.ci.pid "$ROOM"/.reg.pid
echo "Room stopped."
